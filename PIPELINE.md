# Rotina diária @kikinhosurtado

Agenda 20 Reels por dia na @kikinhosurtado (Instagram, vidIQ platformAccountId `41102812442643025`),
em dois blocos de 10 com 3 minutos entre cada um (America/Sao_Paulo, -03:00):
- 12:00, 12:03, 12:06, 12:09, 12:12, 12:15, 12:18, 12:21, 12:24, 12:27
- 18:00, 18:03, 18:06, 18:09, 18:12, 18:15, 18:18, 18:21, 18:24, 18:27

Vídeos de 6 perfis do Italo (todos dele): @florzinhasurtada365, @batmanbeudinn, @pinoquionatv, @risadinhatv_,
@pairulitozueiro e @sigaogarfield. O vidIQ avisa "too_close" (pacing) nesses horários:
Italo pediu esse ritmo em 08/12 sabendo do risco, então mantenha os horários e publique assim mesmo.

Legenda padrão (exata):

```
#TVアニメ「KIKINHOSURTADO」

今回は「神に祝福された、エンターテイメント界の王、KIKINHOSURTADO」についてお届けします！！
```

## Passos

1. `add_repo` italobragioni/kikinho-cortes (access push), clone `--depth 1` em `/home/claude/kikinho-cortes`.
2. Leia `fila.json`. Se já existir a chave `agendados_AAAA_MM_DD` do dia de hoje, pare (o dia já está agendado).
3. Se `editados_prontos` tiver vídeos, use-os ANTES de tudo, na ordem: os arquivos `videos/kikinho_<shortcode>.mp4` já estão
   editados (pule os passos 4-6 para eles) e tire-os de `editados_prontos` ao agendar. Para completar os 20, pegue
   `prioridade_mais_vistos`, na ordem exata (ranking GLOBAL de views de todos os
   tempos dos 6 perfis, pedido do Italo em 09/12; o perfil de cada um está em `prioridade_perfil`); depois `a_importar`; se tiver menos de 24, busque mais dos perfis pelo Apify
   (`POST https://api.apify.com/v2/acts/lance_api~instagram-reels-downloader-api/run-sync-get-dataset-items?timeout=380`
   com `{"profiles":<fila.json perfis_origem>,"profileContentType":"reels","profileResultsLimit":20}`).
   Use só itens cujo `author.username` está em `perfis_origem` (a resposta traz posts de outras contas, ignore)
   e cujo shortcode não está em `ja_postados`, `pulados_marca_de_terceiro` nem em nenhum `agendados_*`.
   Acrescente em `a_importar` intercalando os perfis (um de cada, em rodízio), para o dia sair misturado.
   A resposta do perfil já traz `media.videoUrl`: use direto para os vídeos novos (economiza outra chamada).
4. Para os shortcodes antigos de `a_importar` (sem link): o mesmo actor com `{"urls":[".../reel/<shortcode>/", ...]}`
   → `media.videoUrl` (fbcdn). Separe ~24 para sobrar margem; os que falharem ficam em `a_importar` para o dia seguinte.
5. Para cada link: `vidiq_video_upload` com `url` = videoUrl (não conta no limite de 10 do Instagram) →
   baixe o `videoUrl` do GCS com curl (o sandbox não alcança fbcdn).
6. Edite tudo de uma vez: `./editar.sh entrada.mp4 videos/kikinho_<shortcode>.mp4`.
   - O editar.sh acha a área do vídeo (também caixas com margem branca dos lados, como no @batmanbeudinn),
     procura todas as marcas da pasta `marcas/` e tira todas (Italo pediu em 08/12: todas são perfis dele),
     pondo o @kikinhosurtado no lugar da marca principal.
   - Saída 3 (`PULAR`) = alguma marca se mexe → mova para `pulados_marca_de_terceiro`.
   - Marca nova que aparecer com frequência: recorte em PNG (tamanho real, só o texto) para `marcas/`,
     com nome `1_<perfil>.png` (marca do perfil de origem) ou `2_<nome>.png` (marca de repost).
     Marca que não está na pasta fica no vídeo; vídeos assim podem ser usados (são perfis do Italo).
   - Marca bem transparente (some quadro a quadro): recorte da média do vídeo em `marcas/apagadas/<mesmo nome>.png`;
     o achar_marca.py procura nela pela média de 60 quadros (pegou o @pairulitozueiro apagado em 15/12).
   - Confira 1 frame editado: só o vídeo dentro do template, @kikinhosurtado visível.
7. Precisa de 20 aprovados. Commit `videos/` + `fila.json` e `git -c push.negotiate=true push origin main`.
8. Para cada um: `vidiq_video_upload` com `https://raw.githubusercontent.com/italobragioni/kikinho-cortes/<sha>/videos/<arquivo>`
   → `vidiq_social_post_draft_create` (media = uploadId, text = legenda padrão, destino INSTAGRAM com publishAt
   `AAAA-MM-DDTHH:MM:00-03:00` (um horário da lista acima por vídeo)) → `vidiq_social_post_publish` com postId e revision. Sem legendas pagas.
9. Grave `agendados_AAAA_MM_DD` em `fila.json`, tire os usados de `prioridade_mais_vistos` e `a_importar`, commit e push.
10. Mande ao Italo (SendUserMessage) um resumo curto: quantos agendados, horários, quantos pulados e por quê.

Regras: gastar o mínimo (nada de legendas/edições pagas do vidIQ);
se não houver 20 vídeos limpos, preencha primeiro o bloco das 12h e depois o das 18h, na ordem dos horários, e avise.
