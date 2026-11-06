# Leitura da configuração PCIe do Cidia pelos administradores do PCAD (05/11/2026)

Pedido do autor à lista hpc-users-l em 04/11/2026; resposta de Thiago (administração do PCAD) em 05/11/2026, com a
saída de `sudo lspci -vvv -s af:00.0` e `sudo lspci -vvv -s d8:00.0` no nó cidia, transcrita sem alteração nos dois
arquivos `lspci-vvv-*.txt`. Na mesma resposta: "O nó Saúde apresentou problema em uma das GPUs, removemos ela para
investigarmos melhor o motivo da falha e reestabelecemos o nó com duas GPUs."

Linhas usadas no estudo (iguais nas duas GPUs): `DevCap: MaxPayload 256 bytes`; `DevCtl: MaxPayload 128 bytes,
MaxReadReq 512 bytes`; `RlxdOrd+ ExtTag+`; `LnkCap: Speed 8GT/s, Width x16`; `LnkSta: Speed 2.5GT/s (downgraded),
Width x16` (leitura em repouso; durante as cópias o enlace fica em Gen3, ver as amostras dos estudos); AER sem erros.
