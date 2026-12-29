# Godot — sistemas avançados e qualidade

Versão-alvo: Godot 4.x. Confirme APIs na documentação da versão exata.

## Arquitetura
- Separe lógica, apresentação, dados e persistência.
- Use cenas reutilizáveis e componentes com responsabilidades claras.
- Prefira sinais para comunicação desacoplada.
- Use Autoload apenas para serviços globais necessários.

## Estados e IA de NPCs
Modele comportamentos com estados explícitos, como parado, patrulhando, investigando e seguindo. Defina transições e condições de saída.

## Navegação
Use NavigationRegion e NavigationAgent conforme o jogo. Valide malha, obstáculos e destinos em cada mapa.

## Salvamento
- Versione o formato dos dados.
- Valide dados ao carregar.
- Trate arquivos ausentes ou corrompidos com padrões seguros.
- Não salve referências temporárias de nós como dados persistentes.

## Desempenho
Meça antes de otimizar. Use o profiler para CPU, memória e renderização. Controle resolução de texturas, polígonos, luzes e efeitos conforme a plataforma.

## Testes e depuração
- Teste cenas isoladamente quando possível.
- Faça inicialização headless para detectar erros de carregamento.
- Faça testes visuais e de interação no dispositivo-alvo: headless não valida aparência, toque ou desempenho real.
- Registre versão do Godot, plataforma, passos para reproduzir e mensagem completa.

## Exportação e multiplayer
Mantenha presets por plataforma e teste em hardware real. Em multiplayer, teste latência e sincronização; o comportamento local pode diferir do comportamento em rede.

Documentação oficial: https://docs.godotengine.org/en/stable/
