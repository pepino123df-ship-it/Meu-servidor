# Abrir o ChatGPT dentro do LXQt (Ubuntu no Termux)

Este guia explica como abrir o ChatGPT em uma janela do desktop LXQt executado no Android com Termux, proot-distro e Termux:X11.

> O ChatGPT não vira um agente local do OpenCode. Ele será aberto no navegador, como um site. Os agentes do OpenCode continuam sendo configurados separadamente.

## 1. Entrar no Ubuntu

No Termux normal:

```bash
proot-distro login --shared-tmp ubuntu
```

## 2. Instalar um navegador

No Ubuntu, tente instalar o Falkon:

```bash
apt update
apt install falkon -y
```

Se o pacote não estiver disponível ou o navegador não iniciar, não instale vários navegadores às cegas: confira primeiro a mensagem de erro. Em ambientes proot, navegadores baseados em Snap normalmente não funcionam porque o Snap depende de serviços do sistema que não estão disponíveis nesse ambiente.

## 3. Abrir o ChatGPT

Com o LXQt aberto e a variável DISPLAY configurada para o display usado pelo Termux:X11, abra um terminal no LXQt e execute:

```bash
falkon https://chatgpt.com
```

Entre na sua conta somente no site oficial. Não compartilhe códigos de login, senhas ou cookies.

## 4. Criar um atalho na área de trabalho

No Ubuntu, execute:

```bash
mkdir -p ~/Desktop
cat > ~/Desktop/ChatGPT.desktop <<'EOF'
[Desktop Entry]
Version=1.0
Type=Application
Name=ChatGPT
Comment=Abrir o ChatGPT no navegador
Exec=falkon https://chatgpt.com
Icon=web-browser
Terminal=false
Categories=Network;WebBrowser;
EOF
chmod +x ~/Desktop/ChatGPT.desktop
```

Se o LXQt mostrar um aviso de segurança ao abrir o atalho, escolha a opção para confiar/executar o lançador. Se o diretório da área de trabalho estiver configurado em outro idioma ou caminho, localize a pasta Desktop do usuário antes de mover o arquivo.

## 5. Abrir o ChatGPT automaticamente (opcional)

A inicialização automática pode consumir memória e atrasar o desktop. É melhor começar usando o atalho manual. Se ainda quiser iniciar automaticamente, crie uma entrada de autostart:

```bash
mkdir -p ~/.config/autostart
cp ~/Desktop/ChatGPT.desktop ~/.config/autostart/ChatGPT.desktop
```

Para desfazer:

```bash
rm -f ~/.config/autostart/ChatGPT.desktop
```

## 6. Se o navegador não abrir

No terminal do LXQt, execute:

```bash
falkon https://chatgpt.com
```

Leia a mensagem de erro. Não feche a sessão do Ubuntu nem interrompa instalações em andamento. Se aparecer erro de display, confira se o Termux:X11 está aberto e se `echo $DISPLAY` mostra o display correto (neste setup, normalmente `:1`).

## Observações

- O navegador e o ChatGPT usam memória adicional. Em Android, evite manter muitos aplicativos pesados abertos ao mesmo tempo.
- O ChatGPT aberto no navegador não controla diretamente o Termux, o Ubuntu ou o OpenCode.
- Não guarde senhas em scripts nem em arquivos de atalho.
