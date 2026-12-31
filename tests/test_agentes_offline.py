import unittest
from unittest.mock import MagicMock

from tools.agentes import AGENTES, PROMPTS_ESPECIALISTAS
from tools.orquestrador import (
    AGENTE_FERRAMENTAS_NATIVAS,
    executar_agente,
    executar_agente_com_provedor,
)


class TestCatalogoAgentes(unittest.TestCase):
    def test_catalog_has_34_unique_agents(self):
        ids = [agent["id"] for agent in AGENTES]
        self.assertEqual(len(ids), 34)
        self.assertEqual(len(set(ids)), 34)

    def test_every_agent_has_a_route_or_is_ai_specialist(self):
        ids = {agent["id"] for agent in AGENTES}
        self.assertEqual(ids, set(PROMPTS_ESPECIALISTAS) | set(AGENTE_FERRAMENTAS_NATIVAS))
        self.assertEqual(len(PROMPTS_ESPECIALISTAS), 19)
        self.assertEqual(len(AGENTE_FERRAMENTAS_NATIVAS), 16)


class TestRotasNativasOffline(unittest.TestCase):
    def setUp(self):
        self.tools = {}
        for names in AGENTE_FERRAMENTAS_NATIVAS.values():
            for name in names:
                self.tools[name] = MagicMock(return_value={"sucesso": True, "simulado": True})
        self.tools["consultar_gemini"] = MagicMock(return_value={"sucesso": True})
        self.tools["consultar_ia_gratuita"] = MagicMock(return_value={"sucesso": True})

    def test_default_native_route_for_all_native_agents(self):
        for agent_id, tools in AGENTE_FERRAMENTAS_NATIVAS.items():
            if agent_id in PROMPTS_ESPECIALISTAS:
                continue
            with self.subTest(agent=agent_id):
                args = {"tarefa": "tarefa simulada"} if tools[0] == "coordenar_tarefa" else {}
                result = executar_agente_com_provedor(agent_id, "openrouter", args, self.tools)
                self.assertEqual(result["tipo_execucao"], "ferramenta_nativa")
                self.assertEqual(result["ferramenta_executada"], tools[0])
                self.assertFalse(result["provedor_aplicado"])
                self.assertFalse(result["fallback_tentado"])

    def test_every_secondary_native_tool_can_be_selected(self):
        for agent_id, tools in AGENTE_FERRAMENTAS_NATIVAS.items():
            for tool_name in tools[1:]:
                with self.subTest(agent=agent_id, tool=tool_name):
                    args = {"ferramenta": tool_name}
                    if tool_name == "consultar_tarefa_modelo_3d":
                        args["task_id"] = "task-simulada"
                    result = executar_agente_com_provedor(agent_id, "zai", args, self.tools)
                    self.assertEqual(result["ferramenta_executada"], tool_name)
                    self.assertFalse(result["provedor_aplicado"])

    def test_assets_agent_can_use_polyhaven_without_ai(self):
        result = executar_agente_com_provedor(
            "pesquisa_assets", "openrouter",
            {"ferramenta": "pesquisar_assets_polyhaven", "consulta": "wooden crate"},
            self.tools,
        )
        self.assertEqual(result["ferramenta_executada"], "pesquisar_assets_polyhaven")
        self.tools["consultar_ia_gratuita"].assert_not_called()

    def test_ai_agent_uses_only_explicit_provider_adapter(self):
        result = executar_agente_com_provedor(
            "pesquisa_ia", "zai", {"tarefa": "comparar modelos"}, self.tools
        )
        self.assertEqual(result["tipo_execucao"], "especialista_ia")
        self.assertEqual(result["provedor_escolhido"], "zai")
        self.tools["consultar_ia_gratuita"].assert_called_once()
        self.tools["consultar_gemini"].assert_not_called()

    def test_invalid_tool_is_rejected(self):
        result = executar_agente_com_provedor(
            "unity", "gemini", {"ferramenta": "ferramenta_aleatoria"}, self.tools
        )
        self.assertIn("erro", result)
        self.assertEqual(self.tools["gerar_script_unity"].call_count, 0)

    def test_coordinator_and_agent_listing(self):
        planned = executar_agente("coordenador", {"tarefa": "criar um personagem"}, self.tools)
        listed = executar_agente("coordenador", {"ferramenta": "listar_agentes"}, self.tools)
        self.assertEqual(planned["ferramenta_executada"], "coordenar_tarefa")
        self.assertEqual(listed["ferramenta_executada"], "listar_agentes")

    def test_ai_can_use_gemini_adapter_without_model_override(self):
        result = executar_agente("programacao", {"tarefa": "escrever teste"}, self.tools)
        self.assertEqual(result["tipo_execucao"], "especialista_ia")
        self.tools["consultar_gemini"].assert_called_once()
        self.assertNotIn("modelo", self.tools["consultar_gemini"].call_args.kwargs)


if __name__ == "__main__":
    unittest.main()
