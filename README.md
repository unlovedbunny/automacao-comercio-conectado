# Automação de Coleta de Imagens para E-commerce Pet

Este repositório contém o script desenvolvido para automatizar a extração e padronização de imagens de produtos de um pet shop parceiro dp Projeto de Extensão **Comércio Conectado**, fomentado pela Universidade do Estado do Rio Grande do Norte (UERN). 

## Contexto do Projeto "Comércio Conectado"

O projeto de extensão **Comércio Conectado** tem como foco principal promover a **inclusão digital de pequenos e microempreendedores na Zona Norte**, em especial nos comércios localizados no entorno da universidade. Nossas frentes de atuação incluem:
- Registro e adequação do endereço comercial no Google Maps.
- Criação e configuração de contas corporativas no WhatsApp Business.
- Organização e padronização de catálogos de produtos no meio digital.

## A Problemática e o Processo de Pensamento

Durante a etapa de digitalização e cadastro do catálogo no WhatsApp Business de um pet shop local, nos deparamos com o problema da **quantidade excessiva de produtos** (notoriamente a vasta linha de rações úmidas, sachês e latas com diferentes idades, portes e sabores. Além de outros produtos como rações secas, vermífogos, etc). 

Então, realizar a busca, o download, a verificação de resolução e a renomeação manual de cada um destes produtos tornaria o processo moroso e inviabilizaria o avanço rápido do projeto. 

**O Processo de Solução:**
1. **Identificação do Padrão:** Os produtos possuíam características muito específicas (Marca, Sabor, Indicação de Idade e Tipo de Embalagem).
2. **Definição das Fontes:** Buscadores genéricos de imagem frequentemente retornavam lixo digital, imagens com marca d'água ou fotos não condizentes com a embalagem real unitária (trazendo caixas fechadas ou kits). Defini que buscar nos grandes e-commerces (Mercado Livre) seria a solução ideal, pois agregam fotos reais postadas por varejistas.
3. **Desenvolvimento da Lógica Automática:** Utilizando a biblioteca Selenium (em Python), programei o navegador para realizar a busca exata, filtrar elementos da interface, entrar na página do anúncio unitário e pegar a imagem principal em sua maior resolução. Caso o produto seja escasso no marketplace, implementei um plano de contingência (fallback) para capturar a imagem do Google Images com Safe Search ativo.
4. **Padronização:** Todo o output foi formatado estruturalmente na nomenclatura, pronto para ser importado no catálogo do WhatsApp Business do comerciante.

## Tecnologias Utilizadas

- **Python 3.x**
- **Selenium WebDriver** (Automação de navegador e interação com o DOM)
- **Requests** (Download em raw bytes das imagens extraídas)
- **Regex (re)** (Limpeza e tratamento das URLs extraídas do Mercado Livre)

## Funcionalidades

- Acesso automatizado às listagens de produtos.
- Desvio inteligente de "Packs" e "Kits" (focando no produto unitário).
- Captura na maior resolução nativa do fornecedor.
- Contingência secundária para produtos muito específicos.
- Salva o arquivo final já formatado: `Marca - Sabor - Animal Idade (Embalagem)`.

## Próximos Passos

Esta automação provou ser uma ferramenta vital para acelerar o processo de digitalização. Sendo assim, o script continuará sendo escalado e refatorado para abranger os demais setores da loja (rações secas, acessórios, medicamentos veterinários e brinquedos).

---
*Desenvolvido em prol do fomento tecnológico do microempreendedorismo na Zona Norte.*
