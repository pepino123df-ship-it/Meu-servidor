import io
import json
import os
import unittest
from urllib.error import HTTPError
from unittest.mock import MagicMock, patch

import tools.pesquisa
import tools.imagens_referencia
from tools.consultar_ia_gratuita import consultar_ia_gratuita
from tools.gemini import consultar_gemini, DEFAULT_MODEL
from tools.orquestrador import executar_agente_com_provedor


class FakeResponse:
    status = 200

    def __init__(self, payload):
        self.payload = json.dumps(payload).encode("utf-8")

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self, _limit=-1):
        return self.payload


class TestFreeProviderAPI(unittest.TestCase):
    @patch.dict(os.environ, {"ZAI_API_KEY": "test-key"}, clear=False)
    @patch("tools.consultar_ia_gratuita.urlopen")
    def test_uses_fixed_model_and_parses_response(self, mocked_urlopen):
        mocked_urlopen.return_value = FakeResponse({
            "choices": [{"message": {"content": "resposta simulada"}}]
        })
        result = consultar_ia_gratuita("zai", "teste", "contexto")
        self.assertTrue(result["sucesso"])
        self.assertEqual(result["modelo"], "GLM-4.7-Flash")
        request = mocked_urlopen.call_args.args[0]
        sent = json.loads(request.data.decode("utf-8"))
        self.assertEqual(sent["model"], "GLM-4.7-Flash")
        self.assertEqual(sent["messages"][0]["content"], "contexto")

    @patch.dict(os.environ, {"OPENROUTER_API_KEY": "test-key"}, clear=False)
    @patch("tools.consultar_ia_gratuita.urlopen")
    def test_openrouter_uses_only_free_router(self, mocked_urlopen):
        mocked_urlopen.return_value = FakeResponse({
            "choices": [{"message": {"content": "resposta simulada"}}]
        })
        result = consultar_ia_gratuita("openrouter", "teste")
        self.assertTrue(result["sucesso"])
        self.assertEqual(result["modelo"], "openrouter/free")
        request = mocked_urlopen.call_args.args[0]
        sent = json.loads(request.data.decode("utf-8"))
        self.assertEqual(sent["model"], "openrouter/free")
        self.assertNotIn("models", sent)
        self.assertEqual(request.full_url, "https://openrouter.ai/api/v1/chat/completions")

    @patch.dict(os.environ, {"OPENROUTER_API_KEY": "test-key"}, clear=False)
    @patch("tools.consultar_ia_gratuita.urlopen")
    def test_openrouter_rate_limit_does_not_fallback(self, mocked_urlopen):
        mocked_urlopen.side_effect = HTTPError(
            "https://openrouter.ai/api/v1/chat/completions",
            429, "rate limited", {}, io.BytesIO(b"{}")
        )
        result = consultar_ia_gratuita("openrouter", "teste")
        self.assertFalse(result["sucesso"])
        self.assertEqual(result["http_status"], 429)
        self.assertIn("Nenhum fallback", result["erro"])
        self.assertEqual(mocked_urlopen.call_count, 1)

    @patch.dict(os.environ, {}, clear=True)
    @patch("tools.consultar_ia_gratuita.urlopen")
    def test_missing_key_does_not_send_request(self, mocked_urlopen):
        result = consultar_ia_gratuita("zai", "teste")
        self.assertFalse(result["sucesso"])
        mocked_urlopen.assert_not_called()

    @patch.dict(os.environ, {"ZAI_API_KEY": "test-key"}, clear=False)
    @patch("tools.consultar_ia_gratuita.urlopen")
    def test_invalid_context_is_rejected_before_request(self, mocked_urlopen):
        result = consultar_ia_gratuita("zai", "teste", None)
        self.assertFalse(result["sucesso"])
        mocked_urlopen.assert_not_called()

    @patch.dict(os.environ, {"ZAI_API_KEY": "test-key"}, clear=False)
    @patch("tools.consultar_ia_gratuita.urlopen")
    def test_rate_limit_does_not_trigger_fallback(self, mocked_urlopen):
        mocked_urlopen.side_effect = HTTPError(
            "https://api.z.ai/api/paas/v4/chat/completions",
            429, "rate limited", {}, io.BytesIO(b"{}")
        )
        result = consultar_ia_gratuita("zai", "teste")
        self.assertFalse(result["sucesso"])
        self.assertEqual(result["http_status"], 429)
        self.assertIn("Nenhum fallback", result["erro"])
        self.assertEqual(mocked_urlopen.call_count, 1)


class TestGeminiAPI(unittest.TestCase):
    def test_model_is_fixed(self):
        self.assertEqual(DEFAULT_MODEL, "gemini-3.5-flash-lite")

    @patch.dict(os.environ, {"GEMINI_API_KEY": "test-key", "GEMINI_MODEL": "another-model"})
    def test_caller_cannot_override_model(self):
        import sys
        import types

        fake_google = types.ModuleType("google")
        fake_genai = types.ModuleType("google.genai")
        fake_client = MagicMock()
        fake_client.models.generate_content.return_value.text = "resposta simulada"
        fake_genai.Client = MagicMock(return_value=fake_client)
        fake_google.genai = fake_genai
        with patch.dict(sys.modules, {"google": fake_google, "google.genai": fake_genai}):
            result = consultar_gemini("teste", modelo="modelo-de-custo-desconhecido")
        self.assertTrue(result["sucesso"])
        self.assertEqual(result["modelo"], DEFAULT_MODEL)
        self.assertEqual(
            fake_client.models.generate_content.call_args.kwargs["model"],
            DEFAULT_MODEL,
        )
        fake_client.close.assert_called_once()

    @patch.dict(os.environ, {"GEMINI_API_KEY": "test-key"})
    def test_invalid_input_is_rejected(self):
        result = consultar_gemini(None, contexto="contexto")
        self.assertFalse(result["sucesso"])


class TestAgentRouting(unittest.TestCase):
    def test_provider_is_explicit_and_no_fallback(self):
        from tools.agentes import PROMPTS_ESPECIALISTAS

        agent_id = next(iter(PROMPTS_ESPECIALISTAS))
        fake_call = MagicMock(return_value={"sucesso": True, "resposta": "simulada"})
        result = executar_agente_com_provedor(
            agent_id, "zai", {"tarefa": "teste"},
            {"consultar_ia_gratuita": fake_call},
        )
        self.assertEqual(result["provedor_escolhido"], "zai")
        self.assertFalse(result["fallback_tentado"])
        fake_call.assert_called_once()
        self.assertEqual(fake_call.call_args.kwargs["provedor"], "zai")

    def test_openrouter_is_available_in_agent_selector(self):
        from tools.agentes import PROMPTS_ESPECIALISTAS

        agent_id = next(iter(PROMPTS_ESPECIALISTAS))
        fake_call = MagicMock(return_value={"sucesso": True, "resposta": "simulada"})
        result = executar_agente_com_provedor(
            agent_id, "openrouter", {"tarefa": "teste"},
            {"consultar_ia_gratuita": fake_call},
        )
        self.assertEqual(result["provedor_escolhido"], "openrouter")
        self.assertFalse(result["fallback_tentado"])
        fake_call.assert_called_once()
        self.assertEqual(fake_call.call_args.kwargs["provedor"], "openrouter")

    def test_invalid_provider_is_rejected_without_call(self):
        fake_call = MagicMock()
        result = executar_agente_com_provedor(
            "pesquisa_ia", "provedor-invalido", {"tarefa": "teste"},
            {"consultar_ia_gratuita": fake_call},
        )
        self.assertIn("erro", result)
        fake_call.assert_not_called()


class TestPublicSearchTools(unittest.TestCase):
    def setUp(self):
        # Isola o limitador entre testes; em produção o estado é compartilhado
        # pelas chamadas concorrentes do mesmo processo.
        tools.imagens_referencia._ULTIMA_CHAMADA = 0.0
        tools.imagens_referencia._PROXIMA_CHAMADA_PERMITIDA = 0.0
        with tools.imagens_referencia._CACHE_LOCK:
            tools.imagens_referencia._CACHE_RESULTADOS.clear()

    @patch("tools.imagens_referencia.time.sleep")
    @patch("tools.imagens_referencia.time.monotonic", side_effect=[100.0, 100.0, 100.5, 101.6])
    @patch("tools.imagens_referencia.urlopen")
    def test_wikimedia_serializes_requests_with_minimum_interval(
        self, mocked_urlopen, mocked_monotonic, mocked_sleep
    ):
        mocked_urlopen.return_value = FakeResponse({"query": {"pages": []}})
        request = tools.imagens_referencia.Request("https://commons.wikimedia.org/test")
        tools.imagens_referencia._urlopen_com_limite(request)
        tools.imagens_referencia._urlopen_com_limite(request)
        self.assertEqual(mocked_sleep.call_count, 1)
        self.assertAlmostEqual(mocked_sleep.call_args.args[0], 5.5)
        self.assertEqual(mocked_urlopen.call_count, 2)


    @patch("tools.imagens_referencia.urlopen")
    def test_wikimedia_reuses_cached_results_without_second_request(self, mocked_urlopen):
        mocked_urlopen.return_value = FakeResponse({"query": {"pages": [{
            "title": "File:Castle.jpg",
            "imageinfo": [{
                "mime": "image/jpeg",
                "thumburl": "https://upload.wikimedia.org/thumb.jpg",
                "url": "https://upload.wikimedia.org/full.jpg",
                "descriptionurl": "https://commons.wikimedia.org/wiki/File:Castle.jpg",
            }],
        }]}})
        from tools.imagens_referencia import pesquisar_imagens_referencia
        first = pesquisar_imagens_referencia("medieval castle", "all", 4)
        first["resultados"].clear()
        second = pesquisar_imagens_referencia("medieval castle", "all", 4)
        self.assertEqual(second["total"], 1)
        self.assertEqual(len(second["resultados"]), 1)
        self.assertEqual(mocked_urlopen.call_count, 1)

    @patch("tools.imagens_referencia.urlopen")
    def test_wikimedia_caches_empty_results_briefly(self, mocked_urlopen):
        mocked_urlopen.return_value = FakeResponse({"query": {"pages": []}})
        from tools.imagens_referencia import pesquisar_imagens_referencia
        first = pesquisar_imagens_referencia("unknown test object", "all", 4)
        second = pesquisar_imagens_referencia("unknown test object", "all", 4)
        self.assertEqual(first["total"], 0)
        self.assertEqual(second["total"], 0)
        self.assertEqual(mocked_urlopen.call_count, 1)

    @patch("tools.pesquisa.DDGS")
    def test_web_search_uses_brave_and_discards_invalid_urls(self, mocked_ddgs):
        mocked_ddgs.return_value.text.return_value = [
            {"title": "Godot docs", "href": "https://docs.godotengine.org/", "body": "Official docs"},
            {"title": "Invalid", "href": "javascript:alert(1)", "body": "ignored"},
            {"title": "Godot docs duplicate", "href": "https://docs.godotengine.org/", "body": "duplicate"},
        ]
        from tools.pesquisa import pesquisar_web
        result = pesquisar_web("documentação Godot", 5)
        self.assertEqual(result["total"], 1)
        self.assertEqual(result["resultados"][0]["titulo"], "Godot docs")
        mocked_ddgs.return_value.text.assert_called_once_with(
            "documentação Godot",
            region="br-pt",
            safesearch="moderate",
            max_results=5,
            backend="brave",
        )

    @patch("tools.pesquisa.DDGS")
    def test_web_search_rejects_invalid_limit(self, mocked_ddgs):
        from tools.pesquisa import pesquisar_web
        result = pesquisar_web("teste", True)
        self.assertIn("erro", result)
        mocked_ddgs.assert_not_called()

    @patch("tools.imagens_referencia.urlopen")
    def test_wikimedia_search_uses_file_namespace_without_bitmap_filter(self, mocked_urlopen):
        payload = {
            "query": {
                "pages": [{
                    "title": "File:Castle.jpg",
                    "imageinfo": [{
                        "thumburl": "https://upload.wikimedia.org/thumb.jpg",
                        "url": "https://upload.wikimedia.org/full.jpg",
                        "descriptionurl": "https://commons.wikimedia.org/wiki/File:Castle.jpg",
                        "mime": "image/jpeg",
                        "extmetadata": {"LicenseShortName": {"value": "CC BY-SA 4.0"}},
                    }],
                }]
            }
        }
        mocked_urlopen.return_value.__enter__.return_value.read.return_value = json.dumps(payload).encode()
        from tools.imagens_referencia import pesquisar_imagens_referencia
        result = pesquisar_imagens_referencia("medieval castle", "all", 4)
        self.assertTrue(result["sucesso"])
        self.assertEqual(result["total"], 1)
        self.assertEqual(result["resultados"][0]["licenca"], "CC BY-SA 4.0")
        request = mocked_urlopen.call_args.args[0]
        self.assertIn("gsrnamespace=6", request.full_url)
        self.assertNotIn("gsrwhat=", request.full_url)
        self.assertNotIn("filetype%3Abitmap", request.full_url)

    @patch("tools.imagens_referencia.urlopen")
    def test_wikimedia_api_errors_are_not_reported_as_empty_results(self, mocked_urlopen):
        mocked_urlopen.return_value = FakeResponse({
            "error": {
                "code": "badvalue",
                "info": "Invalid search query",
            }
        })
        from tools.imagens_referencia import pesquisar_imagens_referencia
        result = pesquisar_imagens_referencia("api error regression test")
        self.assertFalse(result["sucesso"])
        self.assertIn("badvalue", result["erro"])
        self.assertIn("Invalid search query", result["erro"])

    @patch("tools.imagens_referencia.time.sleep")
    @patch("tools.imagens_referencia.urlopen")
    def test_cirrussearch_busy_retries_with_backoff(self, mocked_urlopen, mocked_sleep):
        busy = FakeResponse({
            "error": {
                "code": "cirrussearch-too-busy-error",
                "info": "Search is currently too busy. Please try again later.",
            }
        })
        found = FakeResponse({"query": {"pages": [{
            "title": "File:Test image.jpg",
            "imageinfo": [{
                "mime": "image/jpeg",
                "thumburl": "https://upload.wikimedia.org/thumb.jpg",
                "url": "https://upload.wikimedia.org/full.jpg",
                "descriptionurl": "https://commons.wikimedia.org/wiki/File:Test_image.jpg",
            }],
        }]}})
        mocked_urlopen.side_effect = [busy, found]
        from tools.imagens_referencia import pesquisar_imagens_referencia
        result = pesquisar_imagens_referencia("cirrus busy recovery regression")
        self.assertTrue(result["sucesso"])
        self.assertEqual(result["total"], 1)
        self.assertEqual(mocked_urlopen.call_count, 2)
        self.assertGreaterEqual(mocked_sleep.call_args.args[0], 5.0)

    @patch("tools.imagens_referencia.time.sleep")
    @patch("tools.imagens_referencia.urlopen")
    def test_cirrussearch_busy_stops_after_two_retries(self, mocked_urlopen, mocked_sleep):
        busy = FakeResponse({
            "error": {
                "code": "cirrussearch-too-busy-error",
                "info": "Search is currently too busy. Please try again later.",
            }
        })
        mocked_urlopen.side_effect = [busy, busy, busy]
        from tools.imagens_referencia import pesquisar_imagens_referencia
        result = pesquisar_imagens_referencia("cirrus busy exhausted regression")
        self.assertFalse(result["sucesso"])
        self.assertIn("cirrussearch-too-busy-error", result["erro"])
        self.assertEqual(mocked_urlopen.call_count, 3)
        self.assertEqual(mocked_sleep.call_count, 2)
        self.assertGreaterEqual(mocked_sleep.call_args_list[0].args[0], 5.0)
        self.assertGreater(mocked_sleep.call_args_list[1].args[0], 9.9)

    @patch("tools.imagens_referencia.urlopen")
    def test_wikimedia_empty_results_are_valid(self, mocked_urlopen):
        mocked_urlopen.return_value.__enter__.return_value.read.return_value = b'{"query":{"pages":[]}}'
        from tools.imagens_referencia import pesquisar_imagens_referencia
        result = pesquisar_imagens_referencia("nonexistent fictional object")
        self.assertTrue(result["sucesso"])
        self.assertEqual(result["total"], 0)



    @patch("tools.imagens_referencia.urlopen")
    def test_portuguese_query_combines_english_terms_in_single_request(self, mocked_urlopen):
        empty = FakeResponse({"query": {"pages": []}})
        found = FakeResponse({"query": {"pages": [{
            "title": "File:Medieval castle.jpg",
            "imageinfo": [{
                "thumburl": "https://upload.wikimedia.org/thumb.jpg",
                "url": "https://upload.wikimedia.org/full.jpg",
                "descriptionurl": "https://commons.wikimedia.org/wiki/File:Medieval_castle.jpg",
                "mime": "image/jpeg",
                "extmetadata": {"LicenseShortName": {"value": "CC0"}},
            }],
        }]}})
        mocked_urlopen.return_value = found
        from tools.imagens_referencia import pesquisar_imagens_referencia
        result = pesquisar_imagens_referencia("castelo medieval", "all", 5)
        self.assertTrue(result["sucesso"])
        self.assertEqual(result["total"], 1)
        self.assertIn('"castle medieval"', result["consulta"])
        self.assertIn(" OR ", result["consulta"])
        self.assertNotIn(" | ", result["consulta"])
        self.assertEqual(mocked_urlopen.call_count, 1)
        first_request = mocked_urlopen.call_args_list[0].args[0]
        self.assertIn("castle+medieval", first_request.full_url)
        self.assertIn("maxlag=5", first_request.full_url)
        self.assertIn("github.com/pepino123df-ship-it/Meu-servidor", first_request.get_header("User-agent"))

    @patch("tools.imagens_referencia.time.sleep")
    @patch("tools.imagens_referencia.urlopen")
    def test_wikimedia_retries_once_after_rate_limit(self, mocked_urlopen, mocked_sleep):
        limited = HTTPError(
            "https://commons.wikimedia.org/w/api.php", 429, "rate limited",
            {"Retry-After": "0"}, io.BytesIO(b"{}")
        )
        payload = FakeResponse({"query": {"pages": [{
            "title": "File:Fantasy character.jpg",
            "imageinfo": [{
                "mime": "image/jpeg",
                "thumburl": "https://upload.wikimedia.org/thumb.jpg",
                "url": "https://upload.wikimedia.org/full.jpg",
                "descriptionurl": "https://commons.wikimedia.org/wiki/File:Fantasy_character.jpg",
            }],
        }]}})
        mocked_urlopen.side_effect = [limited, payload]
        from tools.imagens_referencia import pesquisar_imagens_referencia
        result = pesquisar_imagens_referencia("personagens de fantasia")
        self.assertTrue(result["sucesso"])
        self.assertEqual(result["total"], 1)
        self.assertEqual(mocked_urlopen.call_count, 2)
        self.assertEqual(mocked_sleep.call_count, 1)
        self.assertGreaterEqual(mocked_sleep.call_args_list[0].args[0], 5.0)

    @patch("tools.imagens_referencia.time.sleep")
    @patch("tools.imagens_referencia.urlopen")
    def test_wikimedia_returns_rate_limit_after_retry_exhausted(self, mocked_urlopen, mocked_sleep):
        limited = HTTPError(
            "https://commons.wikimedia.org/w/api.php", 429, "rate limited",
            {"Retry-After": "0"}, io.BytesIO(b"{}")
        )
        mocked_urlopen.side_effect = [limited, limited, limited]
        from tools.imagens_referencia import pesquisar_imagens_referencia
        result = pesquisar_imagens_referencia("personagens de fantasia")
        self.assertFalse(result["sucesso"])
        self.assertIn("HTTP 429", result["erro"])
        self.assertEqual(mocked_urlopen.call_count, 3)
        self.assertEqual(mocked_sleep.call_count, 2)
        self.assertGreaterEqual(mocked_sleep.call_args_list[0].args[0], 5.0)

    def test_query_translation_removes_portuguese_connectors(self):
        from tools.imagens_referencia import _consulta_alternativa
        self.assertEqual(
            " ".join(_consulta_alternativa("personagens de fantasia").split()),
            "characters fantasy",
        )

    def test_query_translation_keeps_unknown_words(self):
        from tools.imagens_referencia import _consulta_alternativa
        self.assertEqual(
            _consulta_alternativa("castelo medieval em Eldoria"),
            "castle medieval em Eldoria",
        )

    @patch("tools.imagens_referencia.urlopen")
    def test_visual_search_uses_phrase_alternatives(self, mocked_urlopen):
        empty = FakeResponse({"query": {"pages": []}})
        found = FakeResponse({"query": {"pages": [{
            "title": "File:Fantasy character.jpg",
            "imageinfo": [{
                "mime": "image/jpeg",
                "thumburl": "https://upload.wikimedia.org/thumb.jpg",
                "url": "https://upload.wikimedia.org/full.jpg",
                "descriptionurl": "https://commons.wikimedia.org/wiki/File:Fantasy_character.jpg",
                "extmetadata": {"LicenseShortName": {"value": "CC0"}},
            }],
        }]}})
        mocked_urlopen.return_value = found
        from tools.imagens_referencia import pesquisar_imagens_referencia
        result = pesquisar_imagens_referencia("personagens de fantasia", "all", 5)
        self.assertTrue(result["sucesso"])
        self.assertEqual(result["total"], 1)
        self.assertIn('"fantasy character concept art"', result["consulta"])
        self.assertIn(" OR ", result["consulta"])
        self.assertNotIn(" | ", result["consulta"])
        request_url = mocked_urlopen.call_args.args[0].full_url
        self.assertIn("iiprop=url%7Cmime%7Cextmetadata", request_url)
        self.assertIn("intitle%3A", request_url)
        self.assertIn("maxlag=5", request_url)
        self.assertEqual(mocked_urlopen.call_count, 1)
        first_request = mocked_urlopen.call_args_list[0].args[0]
        self.assertIn("fantasy+character+concept+art", first_request.full_url)

    @patch("tools.imagens_referencia.time.sleep")
    @patch("tools.imagens_referencia.urlopen")
    def test_visual_search_uses_specific_environment_terms(self, mocked_urlopen, mocked_sleep):
        mocked_urlopen.return_value = FakeResponse({"query": {"pages": []}})
        from tools.imagens_referencia import pesquisar_imagens_referencia
        result = pesquisar_imagens_referencia("floresta medieval", "all", 5)
        self.assertTrue(result["sucesso"])
        requested = [
            call.args[0].full_url
            for call in mocked_urlopen.call_args_list
        ]
        self.assertIn("medieval+forest+environment", requested[0])
        self.assertNotIn("gsrsearch=forest", requested[0])
        self.assertNotIn("gsrsearch=woodland", requested[0])
        self.assertEqual(len(requested), 2)
        self.assertIn("intitle%3A", requested[0])
        self.assertNotIn("intitle%3A", requested[1])
        self.assertIn("medieval+woodland+landscape", requested[1])
        self.assertIn("fantasy+forest+environment", requested[1])

    @patch("tools.imagens_referencia.time.sleep")
    @patch("tools.imagens_referencia.urlopen")
    def test_character_search_prioritizes_concept_art_terms(self, mocked_urlopen, mocked_sleep):
        mocked_urlopen.return_value = FakeResponse({"query": {"pages": []}})
        from tools.imagens_referencia import pesquisar_imagens_referencia
        result = pesquisar_imagens_referencia("personagens de fantasia", "all", 5)
        self.assertTrue(result["sucesso"])
        requested = [
            call.args[0].full_url
            for call in mocked_urlopen.call_args_list
        ]
        self.assertEqual(len(requested), 2)
        self.assertIn("intitle%3A", requested[0])
        self.assertNotIn("intitle%3A", requested[1])
        self.assertIn("fantasy+character+concept+art", requested[1])
        self.assertIn("fantasy+character+design", requested[1])
        self.assertIn("fantasy+characters", requested[1])

    @patch("tools.imagens_referencia.urlopen")
    def test_visual_search_discards_non_image_files(self, mocked_urlopen):
        mocked_urlopen.return_value = FakeResponse({"query": {"pages": [
            {"title": "File:Paper.pdf", "imageinfo": [{
                "mime": "application/pdf",
                "thumburl": "https://upload.wikimedia.org/pdf-thumb.jpg",
                "url": "https://upload.wikimedia.org/paper.pdf",
                "descriptionurl": "https://commons.wikimedia.org/wiki/File:Paper.pdf",
            }]},
            {"title": "File:Forest.jpg", "imageinfo": [{
                "mime": "image/jpeg",
                "thumburl": "https://upload.wikimedia.org/forest-thumb.jpg",
                "url": "https://upload.wikimedia.org/forest.jpg",
                "descriptionurl": "https://commons.wikimedia.org/wiki/File:Forest.jpg",
            }]},
        ]}})
        from tools.imagens_referencia import pesquisar_imagens_referencia
        result = pesquisar_imagens_referencia("floresta medieval", "all", 5)
        self.assertEqual(result["total"], 1)
        self.assertEqual(result["resultados"][0]["titulo"], "Forest.jpg")

if __name__ == "__main__":
    unittest.main()
