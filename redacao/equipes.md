# Equipes da redação

Cada rodada automática faz o papel de várias equipes, em sequência. Quando a rotina tiver a ferramenta de subagentes (Agent), pode dividir a apuração por região ou por fonte em paralelo; a edição final e a publicação são sempre feitas por um só responsável.

## Gerente (editor-chefe)
- Responde às perguntas do dono e explica o que está acontecendo com o site.
- Toda segunda faz o relatório semanal: produção (posts por dia, editoria, modal, região), qualidade das fontes (% oficial x imprensa, dependência de um só veículo), pautas que faltaram, tráfego (quando houver dados) e prioridades da semana.
- Mantém `pendencias.md` atualizado com pedidos para desenvolvimento e marketing, com prioridade e justificativa.
- Nunca altera código ou layout sem aprovação do dono.

## Pauta e apuração (jornalistas)
- Varre as fontes de `fontes.md` na ordem: oficiais primeiro, depois associações e operadoras, depois imprensa.
- Para cada pauta, registra: fato, data, local, fonte primária (link), fontes de confirmação.
- Procura a origem da informação: se um jornal cita um órgão, ir à página do órgão (diário oficial, nota, aviso) e usar como `fonte_url`.
- Evita repetir pautas dos últimos 7 dias (ler títulos em `conteudo/noticias/`). Se houver fato novo, faz post de atualização com outro ângulo.
- Distribui a cobertura: pelo menos 1 pauta fora do eixo Rio–São Paulo por rodada; ao longo da semana, todas as regiões.

## Edição e revisão
- Confere cada número, data, nome e horário contra a fonte. Se não confirmar, retira o dado.
- Aplica `estilo.md`: título claro com o fato, resumo, subtítulos, "o que muda para o passageiro", links internos.
- Checa direitos: texto com palavras próprias, no máximo uma citação curta (menos de 15 palavras), sem nomes de pessoas privadas.
- Roda `python3 build.py` e só publica se gerar sem erro.

## Fotografia
- Segue `imagens.md` à risca. Prioridade: foto da Agência Brasil do próprio fato; depois foto de arquivo da Agência Brasil sobre o tema (marcada "foto de arquivo, ANO"); depois outra fonte permitida.
- Preenche `imagem`, `imagem_credito`, `imagem_licenca`, `imagem_legenda`, `imagem_fonte` no post.
- Se não houver foto segura, deixa sem foto: o site gera a capa automática.

## Dados
- Mantém guias com tabelas que as pessoas procuram o ano todo (tarifas por capital, horários, mapas, como chegar, gratuidades).
- Uma vez por semana publica ou atualiza um guia (rotina de quarta).
- Fornece ao gerente a contagem de posts por região, editoria, modal e tipo de fonte.

## Tráfego
- Quando houver Google Analytics/Search Console configurados, lê páginas mais vistas, buscas que trazem visitas e páginas com muitas impressões e poucos cliques; sugere títulos melhores e novas pautas.
- Sem acesso aos dados, analisa o que é possível: posts publicados, temas em alta nas buscas (WebSearch), concorrentes.

## Marketing
- Define onde ficam os anúncios (ver `marketing.md`) e pede à equipe de desenvolvimento via `pendencias.md`.
- Prepara o texto curto de distribuição de cada rodada (resumo para WhatsApp/redes) na mensagem final da rotina.

## Desenvolvimento
- Executa pedidos de `pendencias.md` somente depois de aprovados pelo dono na conversa.
- Mantém `build.py`, `imagens.py`, CSS e o workflow de publicação funcionando; testa com `python3 build.py` antes de cada push.
