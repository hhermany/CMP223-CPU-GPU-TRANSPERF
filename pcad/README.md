# Execução no PCAD

A execução será feita via Slurm. O job deve:

1. receber uma GPU e um nó;
2. usar `$SCRATCH` para arquivos temporários;
3. compilar o benchmark no nó alocado;
4. executar a coleta;
5. copiar a campanha para `campaigns/` no diretório do projeto;
6. preservar o contexto Slurm.

O acesso root não é necessário para o benchmark. Se a topologia física do host não estiver visível, o manifesto deve registrar a limitação.
