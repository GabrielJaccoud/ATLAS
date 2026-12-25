# NEXUS no Windows 11 — primeira conexão

O NEXUS é um branch do repositório ATLAS, e não um pacote instalado automaticamente quando SQLite, Ollama ou Qdrant são instalados. O GitHub guarda código, testes, documentação e resultados arquivados; o banco SQLite e os índices Qdrant que forem criados no computador são dados locais e não são enviados automaticamente ao GitHub. Os experimentos previamente executados estão representados por relatórios verificáveis; nenhum checkpoint privado de outro ambiente é presumido como disponível.

## 1. Obter a pasta local

Com Git instalado, abra um PowerShell comum (não precisa de administrador). Execute:

```powershell
Set-Location $HOME
git clone --branch atlas-consciousness-nexus-v0.1 --single-branch https://github.com/GabrielJaccoud/ATLAS.git NEXUS
Set-Location (Join-Path $HOME "NEXUS")
```

Se a pasta NEXUS já existir, não sobrescreva; confira se contém o repositório correto, antes de atualizar. Caso seja solicitada autenticação, use a sessão do GitHub do proprietário, sem compartilhar senha ou token aqui.

Alternativa sem Git: abra [o branch NEXUS](https://github.com/GabrielJaccoud/ATLAS/tree/atlas-consciousness-nexus-v0.1), clique **Code > Download ZIP**, extraia a pasta e abra-a no Explorador. A estrutura precisa conter atlas, scripts e docs.

## 2. Verificar

Abra a pasta scripts e dê duplo clique em **Verificar-NEXUS.cmd**. Ele verifica Python 3.12+, executa apenas o diagnóstico local e mantém a janela aberta. Alternativamente, no PowerShell na raiz do repositório:

```powershell
py -3 -m atlas.worlds.nexus_local --db nexus-meta.sqlite3 --health
```

Se o launcher py não estiver disponível, use python no lugar de py -3, desde que seja Python 3.12 ou superior. O diagnóstico pode criar o banco SQLite e tabelas iniciais no diretório local. Não instala software ou modelos, não abre portas e não indexa registros.

## 3. Conectar

Os serviços Ollama (127.0.0.1:11434) e Qdrant (127.0.0.1:6333) devem estar rodando na máquina local. Se o diagnóstico apontar modelo de embeddings ausente, e o usuário desejar fazer o download, execute com Ollama ativo:

```powershell
ollama pull embeddinggemma
```

Repita o diagnóstico. Somente quando indicar ready true, sincronize o catálogo:

```powershell
py -3 -m atlas.worlds.nexus_local --db nexus-meta.sqlite3 --sync
```

Não exponha as portas à internet. Nenhum serviço remoto precisa conectar-se ao computador. O script PowerShell Conectar-NEXUS.ps1 traz opções adicionais para serviços e sincronização; não se deve alterar a política de segurança global do Windows para rodá-lo.

## 4. Atualizações futuras

Em uma cópia obtida com Git, depois de conferir que não há edições conflitantes:

```powershell
Set-Location (Join-Path $HOME "NEXUS")
git pull --ff-only
```

A importação de novos arquivos não equivale à sincronização dos bancos locais; fazer backup e manter os dados privados fora dos commits. Na instalação por ZIP, obter nova cópia preservando o banco local e dados.
