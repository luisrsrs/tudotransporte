# Política de imagens (leitura obrigatória antes de usar qualquer foto)

> **REGRA DO DONO (06/12/2026): TODO POST PRECISA TER FOTO REAL.** Notícia, breaking news, opinião e guia. Ordem de busca:
> 1. foto do próprio local, linha, estação, veículo ou empresa do fato (Wikimedia Commons);
> 2. se não houver, foto de arquivo relacionada: a estação, a linha, a rodoviária, o tipo de veículo, o porto ou a cidade — com "(foto de arquivo)" na legenda;
> 3. outras fontes permitidas abaixo.
> Antes de encerrar, conferir no log do deploy (`grep -E "HTTP |aviso"`) que nenhum post novo ficou "sem foto" e que nenhuma foto falhou; se falhou, trocar e publicar de novo. Post sem foto só se for impossível achar qualquer imagem livre relacionada, e isso precisa ser avisado ao dono na mensagem final.

Objetivo: ter fotos reais e atuais sem risco jurídico. A Lei de Direitos Autorais (Lei 9.610/98) protege toda fotografia; só podemos usar fotos cuja licença permita reuso, sempre com crédito do autor.

## Fontes permitidas (em ordem de preferência)

1. **Wikimedia Commons (preferencial, automático)** – no campo `imagem`, escreva `commons:Nome do arquivo.jpg` (o nome exato que aparece em commons.wikimedia.org/wiki/File:...). Ao publicar, o site consulta o Commons, **confere a licença** (só aceita CC0, domínio público, CC BY e CC BY-SA; recusa NC/ND), baixa a foto e preenche sozinho o crédito (`Autor / Wikimedia Commons`), a licença e o link. Você só precisa escrever `imagem_legenda`.
   - Como achar: WebSearch com `allowed_domains: ["commons.wikimedia.org"]` (ex.: "CPTM trem estação File jpg", "Rodoviária Tietê File jpg"). Prefira fotos sem pessoas em primeiro plano. Muitas fotos da Agência Brasil anteriores a 2017 também estão no Commons.
2. **Agência Brasil (EBC)** – agenciabrasil.ebc.com.br. ATENÇÃO: o site da Agência Brasil bloqueia download automático (HTTP 403) e nós respeitamos esse bloqueio; por isso a foto não aparece se for usada direto. Use a mesma foto pelo Commons quando existir. Fotos de livre reprodução com crédito obrigatório no formato `Nome do Fotógrafo/Agência Brasil`.
   - NÃO usar fotos marcadas "direitos reservados" (agências parceiras internacionais), nem fotos que a Agência Brasil reproduz de terceiros (ex.: "Divulgação/...", "Reprodução/...", "Governo do Rio", "Prefeitura de X"). Só vale quando o crédito termina em `/Agência Brasil`.
   - Como achar: WebSearch com `allowed_domains: ["agenciabrasil.ebc.com.br"]` (ex.: "Agência Brasil trem CPTM", "Agência Brasil rodoviária"). Abrir a matéria ou a página `/foto/...` com WebFetch e pedir a URL literal da imagem e o crédito.
   - URL a usar no campo `imagem`: o arquivo original, no formato `https://agenciabrasil.ebc.com.br/sites/default/files/thumbnails/image/...jpg` (é o link "Download Original" ou o arquivo que aparece dentro da URL da og:image). Não usar as URLs `imagens.ebc.com.br/...=/...` (são assinadas e mudam).
3. **Wikimedia Commons por URL** – só arquivos com licença CC0, Domínio Público, CC BY ou CC BY-SA. Crédito: `Autor / Wikimedia Commons`; licença: ex. `CC BY-SA 4.0`. Usar a URL do arquivo em `upload.wikimedia.org`.
4. **Flickr** – só fotos marcadas CC0, Public Domain Mark, CC BY ou CC BY-SA (nada com NC ou ND). Preferir contas oficiais de governos e operadoras que publicam com essas licenças.
5. **Órgãos públicos com termo de uso explícito** (ex.: Agência Senado, Agência Câmara) – só quando a página disser que o uso é livre com crédito.

## Proibido
- Fotos de jornais, portais, sites de operadoras ou empresas sem licença explícita, Google Imagens, Instagram, Facebook, X, WhatsApp.
- Logotipos e marcas como imagem principal.
- Fotos em que uma pessoa privada identificável é o foco (rosto em primeiro plano), fotos de crianças, vítimas, acidentes com feridos.
- Fotos de figuras públicas (políticos, artistas) como imagem do post.
- Editar a foto de forma que mude seu sentido. (Cortar e redimensionar pode.)

## Regras de uso
- Foto de outro dia/ano: legenda termina com `(foto de arquivo, ANO)`.
- A legenda descreve o que está na foto com palavras próprias; nunca afirmar que a foto é do fato do dia se não for.
- Campos no cabeçalho do post:
```
imagem: commons:Rodoviária Novo Rio 001.JPG
imagem_legenda: Rodoviária Novo Rio, no Rio de Janeiro (foto de arquivo)
```
(Para outras fontes, preencher também `imagem_credito`, `imagem_licenca` e `imagem_fonte`.)
- O site baixa a foto na publicação (GitHub Actions), reduz para 1200 px e mostra o crédito com link. Se não baixar, usa a capa automática; nada quebra.
- Se nenhuma foto livre relacionada existir: não preencher `imagem` (o site gera a capa com o título) e avisar o dono. Isso deve ser exceção.

## Em caso de reclamação de direitos
Remover a foto do post imediatamente (apagar os campos `imagem*`), publicar, e avisar o dono.
