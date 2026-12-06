# Política de imagens (leitura obrigatória antes de usar qualquer foto)

Objetivo: ter fotos reais e atuais sem risco jurídico. A Lei de Direitos Autorais (Lei 9.610/98) protege toda fotografia; só podemos usar fotos cuja licença permita reuso, sempre com crédito do autor.

## Fontes permitidas (em ordem de preferência)

1. **Agência Brasil (EBC)** – agenciabrasil.ebc.com.br. Fotos de livre reprodução com crédito obrigatório no formato `Nome do Fotógrafo/Agência Brasil`.
   - NÃO usar fotos marcadas "direitos reservados" (agências parceiras internacionais), nem fotos que a Agência Brasil reproduz de terceiros (ex.: "Divulgação/...", "Reprodução/...", "Governo do Rio", "Prefeitura de X"). Só vale quando o crédito termina em `/Agência Brasil`.
   - Como achar: WebSearch com `allowed_domains: ["agenciabrasil.ebc.com.br"]` (ex.: "Agência Brasil trem CPTM", "Agência Brasil rodoviária"). Abrir a matéria ou a página `/foto/...` com WebFetch e pedir a URL literal da imagem e o crédito.
   - URL a usar no campo `imagem`: o arquivo original, no formato `https://agenciabrasil.ebc.com.br/sites/default/files/thumbnails/image/...jpg` (é o link "Download Original" ou o arquivo que aparece dentro da URL da og:image). Não usar as URLs `imagens.ebc.com.br/...=/...` (são assinadas e mudam).
2. **Wikimedia Commons** – só arquivos com licença CC0, Domínio Público, CC BY ou CC BY-SA. Crédito: `Autor / Wikimedia Commons`; licença: ex. `CC BY-SA 4.0`. Usar a URL do arquivo em `upload.wikimedia.org`.
3. **Flickr** – só fotos marcadas CC0, Public Domain Mark, CC BY ou CC BY-SA (nada com NC ou ND). Preferir contas oficiais de governos e operadoras que publicam com essas licenças.
4. **Órgãos públicos com termo de uso explícito** (ex.: Agência Senado, Agência Câmara) – só quando a página disser que o uso é livre com crédito.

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
imagem: https://agenciabrasil.ebc.com.br/sites/default/files/thumbnails/image/2026/12/05/1000016947.jpg
imagem_credito: Fernando Frazão/Agência Brasil
imagem_licenca: Uso livre com crédito (Agência Brasil)
imagem_legenda: Show na Central do Brasil abre o Trem do Samba 2026
imagem_fonte: https://agenciabrasil.ebc.com.br/... (página onde a foto foi encontrada)
```
- O site baixa a foto na publicação (GitHub Actions), reduz para 1200 px e mostra o crédito com link. Se não baixar, usa a capa automática; nada quebra.
- Sem foto segura: não preencher `imagem`. O site gera uma capa com o título para WhatsApp, redes e Google.

## Em caso de reclamação de direitos
Remover a foto do post imediatamente (apagar os campos `imagem*`), publicar, e avisar o dono.
