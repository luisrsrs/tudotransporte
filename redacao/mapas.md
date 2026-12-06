# Regras dos mapas (definidas pelo dono em 06/12/2026)

1. **Sempre geográfico:** as linhas ficam sobrepostas ao mapa real da região, no traçado e na distância verdadeiros. Nada de diagrama esquemático fora de escala.
2. **Nenhuma estação omitida:** todas as estações em operação aparecem no mapa com nome e na lista "Todas as estações, linha por linha" logo abaixo.
3. **Respeitar disposição e distância** de cada ramal, extensão e linha, como estão no terreno.
4. **Só o que opera:** estações e linhas em obras ficam fora do traçado (podem ser citadas no texto).

## Como funciona
- Dados: OpenStreetMap (ODbL), baixados pelo workflow "Atualizar dados dos mapas" (`scripts/mapas_osm.py`) para `dados/mapas/<cidade>.geojson`. Crédito "© colaboradores do OpenStreetMap" aparece no mapa e no texto.
- No guia, a linha `[[mapa:<cidade>]]` desenha o mapa interativo (Leaflet) e a lista completa de estações.
- Nova cidade: acrescentar o recorte (sul, oeste, norte, leste) em `CIDADES` no script, disparar o workflow (`gh api -X POST repos/luisrsrs/tudotransporte/actions/workflows/dados-mapas.yml/dispatches -f ref=main -f "inputs[cidades]=<cidade>"`), esperar o commit dos dados, conferir a lista de estações de cada linha contra a fonte oficial da operadora e corrigir nomes em `NOME_FIX` / estações em obras em `NAO_OPERA`.
- Se a API do OpenStreetMap estiver fora do ar (erro 502/504), tentar de novo mais tarde; os dados antigos continuam valendo.
