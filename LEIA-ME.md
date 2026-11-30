# Tudo Transporte — como colocar o site no ar

Site estático de notícias e guias sobre ônibus e transporte público, com o simulador de letreiro. Não precisa de servidor nem banco de dados: a hospedagem no GitHub Pages é gratuita.

## Estrutura

```
site.json             configurações (nome, endereço, e-mail, AdSense)
conteudo/noticias/    uma notícia por arquivo .md
conteudo/guias/       guias (conteúdo permanente, bom para o Google)
paginas/              Sobre, Contato, Privacidade, Termos e o simulador
assets/               estilo, letreiro LED e simulador
build.py              gera o site na pasta site/
.github/workflows/    publica sozinho no GitHub Pages a cada alteração
```

## 1. Publicar de graça (GitHub Pages)

1. Crie uma conta em github.com e um repositório público chamado `tudotransporte`.
2. Envie todos os arquivos desta pasta (botão **Add file → Upload files**, pode arrastar a pasta inteira, inclusive `.github`).
3. No repositório: **Settings → Pages → Source: GitHub Actions**.
4. Depois de ligar o domínio (passo 2), o site abre em `https://tudotransporte.com.br`.

## 2. Ligar o domínio tudotransporte.com.br (já registrado)

O `site.json` já está configurado para `https://tudotransporte.com.br`.

1. No Registro.br, abra o domínio → **DNS** → **Editar zona** e crie:
   - 4 registros **A** para `tudotransporte.com.br` apontando para: 185.199.108.153, 185.199.109.153, 185.199.110.153 e 185.199.111.153;
   - 1 registro **CNAME** para `www` apontando para `SEU-USUARIO.github.io`.
2. No GitHub: **Settings → Pages → Custom domain** → digite `tudotransporte.com.br` → **Save**. Quando o certificado ficar pronto, marque **Enforce HTTPS** (pode levar algumas horas).
3. Crie o e-mail `contato@tudotransporte.com.br` no Zoho Mail (plano gratuito): ele vai pedir registros TXT e MX, que você adiciona na mesma tela de DNS do Registro.br.

## 3. Google Search Console (para aparecer nas buscas)

1. Acesse search.google.com/search-console, adicione o domínio e confirme.
2. Envie o sitemap: `https://tudotransporte.com.br/sitemap.xml`.

## 4. Google AdSense (quando tiver conteúdo suficiente)

O AdSense costuma recusar sites com pouco conteúdo. Recomendação: peça a aprovação quando tiver **pelo menos 20 a 30 notícias e 8 a 10 guias** publicados, com o domínio próprio funcionando.

1. Cadastre o site em adsense.google.com.
2. Copie o código do editor (`ca-pub-XXXXXXXXXXXXXXXX`) para `"adsense_client"` no `site.json`.
3. O site passa a carregar os anúncios automáticos e gera o `ads.txt` sozinho.
4. Opcional: coloque o ID do Google Analytics (`G-XXXXXXX`) em `"ga_id"`.

## 5. Publicar uma notícia nova

Crie um arquivo em `conteudo/noticias/` com o nome `AAAA-MM-DD-titulo-curto.md`:

```
---
titulo: Título da notícia
data: 2026-11-30
resumo: Uma ou duas frases que aparecem na lista e no Google.
modal: Ônibus
categoria: Frota
cidade: Curitiba (PR)
fonte_nome: Nome do site de origem
fonte_url: https://link-da-reportagem-original
---
Texto em parágrafos. Use ## para subtítulos e - para listas.
```

No GitHub pelo celular: abra a pasta `conteudo/noticias` → **Add file → Upload files** → envie o `.md` → **Commit**. O site se atualiza sozinho em 1 a 2 minutos.

O campo `modal` define em qual item da barra lateral a notícia aparece: Ônibus, Trens, Metrô, VLT, BRT ou Rodoviário. Para mais de um, separe por vírgula (ex.: `modal: Trens, Metrô`).

Para deixar uma notícia guardada sem publicar, adicione `rascunho: sim` no cabeçalho.

## Regras para não ter problemas

- Escreva sempre com suas palavras e coloque o link da fonte. Nunca copie parágrafos de outros sites (o Google pune e o AdSense recusa).
- Não use fotos tiradas de outros sites. Use fotos suas ou de bancos gratuitos com licença.
- Evite logotipos de empresas e fabricantes no simulador e nas imagens.

## Testar no computador (opcional)

```
python3 build.py
python3 -m http.server --directory site
```
Abra http://localhost:8000
