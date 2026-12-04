# Revisão do diagnóstico — 11/10/2026

Esta nota corrige a conclusão anterior de que a infraestrutura necessariamente exige reparo no armazenamento. A causa administrativa/física ainda não foi determinada. Não alterar arquivos históricos ou pacotes de resultados.

## Regras oficiais

Página https://gppd-hpc.inf.ufrgs.br/ lida nesta revisão; cópia de referência remota `slurm-logs/pcad-instrucoes-revisao.html`. Seção 7.1 oferece Guix, pede `guix pull` para criar o primeiro perfil e recomenda `guix shell` em vez de `guix install`. Não foi encontrada proibição de Guix/R nessa orientação. Seção 3.3 proíbe processamento pesado e processos persistentes em segundo plano no frontend. O controlador anterior de submissões já terminou; próximos controladores devem executar em alocação Slurm. Edição/gerência de arquivos/submissão leve permanecem no frontend.

## Diagnóstico reproduzido

Job Slurm 830200, draco7, 11/10/2026 05:39 UTC; logs `slurm-logs/revisao-guix-R-830200.out` e `.err`. Nenhuma instalação ou alteração administrativa.

- R e Rscript em `/usr/bin` funcionaram: R 4.2.2 Patched, sessionInfo, saída 0.
- readr/dplyr/tidyr/ggplot2/rmarkdown/knitr não foram carregáveis nas bibliotecas padrão deste job. Isso não prova ausência em outros ambientes/nós, nem bloqueio do R.
- Guix global `/usr/local/bin/guix`, sem variáveis de bibliotecas Guile/LD herdadas, falhou com SIGBUS (135).
- Leitura direta por Python dos primeiros 4096 bytes de `/gnu/store/2dqynvxbfhw39bq8phw3kbpxcpd5yg0a-guile-3.0.9/lib/libguile-3.0.so.1` retornou OSError errno 5, Input/output error. A falha independe de criar um ambiente R pelo Guix.
- Store montado NFS4; 1,5 TiB livres (17% usado), HOME 31 TiB livres. Espaço global livre não exclui quota individual; comando quota indisponível neste job, portanto quota não foi verificada.
- Perfis `~/.config/guix/current` e `~/.guix-profile` ausentes. Inicialização indicada pela documentação ainda pendente. A ausência não demonstra causa do erro de leitura/SIGBUS.

Conclusão: problema reproduzido na leitura de uma dependência do Guix no ambiente testado. Não demonstrado bloqueio por regra, falta de espaço, falha física de disco ou necessidade específica de intervenção administrativa. Não generalizar a todas as máquinas. Antes de instalar, investigar alcance por nó e caminho/perfil disponível; não executar reparo do store compartilhado.

## Trace: correção ainda incompleta

Aula 11 (PDF português, páginas 20–25) descreve custo de monitores de software e mecanismos de redução: buffers, amostragem, ativação seletiva, análise posterior, prioridade conforme requisitos; monitores de hardware têm perturbação muito menor. Não estabelece custo zero universal para software.

Código atual reserva o buffer antes da janela e escreve JSON depois, mas consulta o relógio duas vezes e grava um registro por cópia dentro da janela. Isso consome CPU/memória do próprio processo. Não existe coletor concorrente de escrita nessa janela. Separar baterias evita contaminar a medição principal, porém não reduz sozinho o custo das sondas no diagnóstico.

Controle exploratório anterior: diferenças de 2,94%–33,17% em lunaris; três pares e possível deriva impedem atribuição causal completa. Não considerar trace corrigido ou overhead zero. Próxima revisão deve reduzir granularidade/ativar eventos seletivamente, manter buffer pré-alocado e descarga posterior, registrar perdas/escopo, e repetir controle pareado e randomizado com/sem sondas antes de aceitar o desenho. Se houver monitor externo, reservar recursos na alocação e avaliar interferência residual. Campanha formal permanece pendente.
