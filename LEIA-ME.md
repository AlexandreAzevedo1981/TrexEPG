# EPG playlist1 – scripts

Estes scripts criam o ficheiro **EPG_playlist1.xml.gz** para o Televizo a partir de um EPG de origem (XMLTV `.xml.gz`) e da tua playlist `playlist1.m3u`.
**A playlist M3U nunca é alterada.** As associações são todas feitas do lado do EPG: os canais do EPG ficam com o `tvg-id` da M3U, ou com o `tvg-name` quando o canal não tem `tvg-id`.

## Requisitos
- Python 3.9 ou superior
- `pip install unidecode zopfli`
- `zcat`, que já vem com Linux e macOS. No Windows usa o WSL.

## Atualizar o EPG (uso normal)
Quando tiveres um EPG de origem novo, corre:

```
./atualizar_epg.sh epg_origem.xml.gz playlist1.m3u
```

Isto gera `EPG_playlist1.xml.gz`, com a programação a partir do dia de hoje. Para manter o link no Televizo, carrega o ficheiro no Google Drive com "Gerir versões › Carregar nova versão".

As associações já decididas, incluindo todas as correções manuais, estão guardadas nos ficheiros `.json` e são reutilizadas. Os canais que deixarem de ter programação no EPG de origem passam a mostrar o nome do canal.

## O que o EPG final faz
- **Associação:** só associa canais do mesmo país do grupo. As correções manuais estão em `extra_map.json`.
- **Reservas** nos canais sem EPG:
  - Canais normais: o nome do canal, com logótipo e categoria.
  - Canais PPV e de eventos: o evento ou "Sem evento agendado".
  - Cabeçalhos de grupo: aparecem como **━━━ PAÍS ━━━**.
- **Buracos:** quando não há programação, aparece o nome do canal. Os programas com mais de 10 horas são cortados em 3 horas.
- **Horários:** estão todos na hora de Lisboa, com a hora de verão aplicada automaticamente.
- **Títulos:** levam o detalhe junto ("Programa · Detalhe"). Não há descrições nem imagens de programas.
- **Letras latinas:** os títulos em cirílico, grego, árabe, hebraico, chinês, etc. são convertidos para letras latinas.
- **Categorias:** são normalizadas para Desporto, Notícias, Filmes, Séries, Infantil, Documentários, Música, Religião, Entretenimento, Rádio e Adultos.
- **Compressão:** é feita com zopfli, que dá ficheiros cerca de 8% mais pequenos e continua a ser gzip normal.

## Ficheiros
| Ficheiro | Função |
|---|---|
| `atualizar_epg.sh` | Corre tudo de uma vez |
| `00_preparar.py` | Lê o EPG e a M3U e cria `epg_ch.json`, `prog_counts.txt`, `all.json` e as listas por grupo. Não guarda URLs nem credenciais. |
| `construir_epg.py` | Constrói o EPG (`--epg`, `--saida`, `--inicio AAAA-MM-DD`, `--dias 15`) |
| `compactar.py` | Recomprime com zopfli, em paralelo |
| `ph3.py` | Nomes, categorias e eventos das reservas |
| `translit.py` | Conversão para letras latinas |
| `categorias.py` | Normalização das categorias |
| `mlib.py` | Funções de associação por nome |
| `match.py`, `match2.py`, `match3.py`, `match4.py`, `match_all.py` | Associação automática (PT, grupos pedidos, grupos dos ecrãs, DE/AT/CH/IT/NL e restantes) |
| `bein_rules.py`, `es_rules.py` | Regras específicas para o beIN árabe e os canais espanhóis |
| `match*.json`, `extra_map.json` | **Decisões guardadas**, incluindo as correções manuais. Não apagar. |

## Refazer as associações do zero (avançado)
Só é preciso se a playlist mudar muito. Corre primeiro `00_preparar.py` e depois, por esta ordem: `match.py`, `match2.py`, `match3.py`, `match4.py`, `match_all.py`, `construir_epg.py` e `compactar.py`.

Atenção: `match.json` e `extra_map.json` têm correções feitas à mão. Antes de correr `match.py` faz uma cópia de `match.json`, porque o script substitui-o.

## Limitações
- Quando a M3U dá o mesmo `tvg-id` a canais diferentes, o Televizo mostra o mesmo guia em todos eles. Exemplos: TVI e TVI Internacional, Clan e 24H TVE, DAZN 1 PT e Eleven 4K. Isto só se resolve na M3U.
- A conversão para letras latinas não é uma tradução. No árabe e no hebraico o texto fica pouco legível, porque estes alfabetos não escrevem as vogais.

## Automático no GitHub (todos os dias)
O ficheiro `.github/workflows/epg.yml` faz tudo sozinho todos os dias às 04:23 UTC:
1. Descarrega o EPG de origem: https://epgshare01.online/epgshare01/epg_ripper_ALL_SOURCES1.xml.gz
2. Descarrega a playlist, se configurares o segredo `M3U_URL`. Se não configurares, usa o `all.json` guardado.
3. Aplica todos os scripts e valida o XML.
4. Publica o resultado num endereço fixo:
   `https://github.com/<UTILIZADOR>/<REPOSITORIO>/releases/download/epg/EPG_playlist1.xml.gz`

Outras configurações:
- Para mudar o EPG de origem: Settings › Secrets and variables › Actions › Variables › `EPG_URL`.
- Para mudar a hora: altera a linha `cron` no `epg.yml`.
