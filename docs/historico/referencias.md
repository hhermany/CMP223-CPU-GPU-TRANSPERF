# Referências

## Documentação oficial

1. **NVIDIA Corporation.** *CUDA C++ Best Practices Guide.* 2026.
   - Seções: Pinned Memory, Data Transfers.
   - URL: https://docs.nvidia.com/cuda/cuda-c-best-practices-guide/

2. **NVIDIA Corporation.** *CUDA Runtime API.* 2026.
   - Seções: Memory Management, API Synchronization Behavior.
   - URL: https://docs.nvidia.com/cuda/cuda-runtime-api/

3. **PCI-SIG.** *PCI Express Base Specification.*
   - URL: https://pcisig.com/specifications

4. **AMD.** *HIP Programming Guide.* ROCm Documentation, 2026.
   - Seções: Memory Management, `hipMemcpy`, Pinned/Page-Locked Host Memory.
   - URL: https://rocm.docs.amd.com/projects/HIP/en/latest/
   - **Nota:** referência que justifica a extensão do benchmark a GPUs AMD
     (`benchmark/gpu_transfer_benchmark_hip.cpp`) com o mesmo protocolo de
     medição usado para CUDA — sugestão direta do Prof. Lucas no feedback
     verbal de 2026-09-04 ("é tu fazer o programa em Cuda e de repente
     talvez até em AMD").

## Literatura acadêmica

5. **Jain, R.** *The Art of Computer Systems Performance Analysis: Techniques for Experimental Design, Measurement, Simulation, and Modeling.* John Wiley & Sons, New York, 1991. ISBN 0-471-50336-3.

6. **Danalis, A., Marin, G., McCurdy, C., Meredith, J. S., Roth, P. C., Spafford, K., Tipparaju, V., Vetter, J. S.** *The Scalable Heterogeneous Computing (SHOC) Benchmark Suite.* In Proceedings of the 3rd Workshop on General-Purpose Computation on Graphics Processing Units (GPGPU-3), ACM, 2010, p. 63–74. DOI: 10.1145/1735688.1735702

7. **Nesi, L. L., Schnorr, L. M.** *Detection, Evaluation and Mitigation of Resource Affinity and Communication Contention Problems in a Task-Based Runtime over Heterogeneous Clusters.* In Anais do XXI Simpósio em Sistemas Computacionais de Alto Desempenho (WSCAD), Sociedade Brasileira de Computação, 2020, p. 275–286.

    **Nota:** Este artigo e relevante para o presente trabalho pois discute afinidade de recursos e contencao de comunicacao em sistemas heterogeneos CPU-GPU — problemas que podem afetar medicoes de transferencia quando a topologia NUMA, afinidade de CPU e estado do enlace PCIe nao sao controlados. Nossa metodologia de preflight e coleta de metadados (Secao Controles e Limitacoes) incorpora essas recomendacoes para evitar variabilidade nao explicada nas medicoes.

8. **Collberg, C., Proebsting, T., Warren, A. M.** *Repeatability and Benefaction in Computer Systems Research — A Study and a Modest Proposal.* Technical Report, University of Arizona, 2015.

## Benchmarking e metodologia estatística

9. **Hoefler, T., Belli, R.** *Scientific Benchmarking of Parallel Computing Systems: Twelve Ways to Tell the Masses when Reporting Performance Results.* In: Proceedings of SC15 (International Conference for High Performance Computing, Networking, Storage and Analysis), 2015. DOI: 10.1145/2807591.2807644. URL: https://htor.inf.ethz.ch/publications/img/hoefler-scientific-benchmarking.pdf

   **Nota:** fórmula usada para justificar estatisticamente N=30 a partir do
   CoV observado no piloto — ver `docs/historico/metricas.md`, seção "Número de
   repetições".

10. **Georges, A., Buytaert, D., Eeckhout, L.** *Statistically Rigorous Java Performance Evaluation.* In: Proceedings of OOPSLA, 2007. DOI: 10.1145/1297027.1297033. URL: https://www2.ccs.neu.edu/racket/Performance/andy-georges-paper.pdf

    **Nota:** referência que justifica a prática, adotada a partir de
    2026-09-07 e implementada em `analysis/analisar_campanhas.py`, de
    reportar o intervalo de confiança de 95% calculado sobre os dados
    **reais** de cada campanha de validação (não apenas uma projeção feita a
    partir de um piloto de outra máquina) — ver `docs/historico/metricas.md`, seção
    "Número de repetições". Essa verificação retroativa mostrou que a
    campanha de validação do `cidia` não atinge a meta de precisão de 5% em 7 das
    20 condições medidas, o que motivou a correção metodológica.

11. **Kalibera, T., Jones, R.** *Rigorous Benchmarking in Reasonable Time.* In: Proceedings of ISMM (International Symposium on Memory Management), 2013. DOI: 10.1145/2464157.2464160.

12. **Bailey, D. H.** *Twelve Ways to Fool the Masses When Giving Performance Results on Parallel Computers.* Supercomputing Review, 1991. URL: https://www.davidhbailey.com/dhbpapers/twelve-ways.pdf

13. **Hockney, R. W.** *The Communication Challenge for MPP: Intel Paragon and Meiko CS-2.* Parallel Computing, v. 20, n. 3, p. 389–398, 1994. DOI: 10.1016/0167-8191(94)90171-6.

## Especificações oficiais de hardware (geração/lanes PCIe por modelo de GPU)

Levantadas em 2026-09-08 a pedido do Henrique, para que a tabela "Achado principal" de
`analysis/resultados-comparativos.md` e a tabela de cobertura de `docs/historico/inventario-maquinas.md` comparem o
throughput PCIe **efetivamente medido** contra o throughput **nominal declarado pelo próprio fabricante**
(não uma suposição), permitindo mostrar exatamente quanto do link nominal cada máquina do PCAD realmente
entrega.

14. **NVIDIA Corporation.** *GeForce GTX 1080 Ti User Guide.*
    - URL: https://www.nvidia.com/content/geforce-gtx/gtx_1080_ti_user_guide.pdf
    - **Nota:** especifica "PCI Express 3.0 ×16 graphics card" — referência de spec para `beagle` e
      `saude` (GTX 1080 Ti). O `beagle` foi medido em Gen2 ×8 real (ver
      `analysis/resultados-comparativos.md`), abaixo do máximo suportado pela placa segundo esta
      especificação.

15. **NVIDIA Corporation.** *GeForce RTX 2080 Ti User Guide.*
    - URL: https://www.nvidia.com/content/geforce-gtx/GEFORCE_RTX_2080Ti_User_Guide.pdf
    - **Nota:** especifica "PCI Express 3.0 ×16" — referência de spec para `cidia` (RTX 2080 Ti), que
      bate com o link real medido (Gen3 x16).

16. **NVIDIA Corporation.** *GeForce RTX 4090 — página oficial de especificações.*
    - URL: https://www.nvidia.com/en-us/geforce/graphics-cards/40-series/rtx-4090/
    - **Nota:** confirma suporte a "PCI Express Gen 4"; a largura x16 não é declarada explicitamente
      nessa página, mas é confirmada de forma consistente pelas placas parceiras listadas no NVIDIA
      Marketplace ("PCI Express 4.0 x16", ex. Gigabyte/MSI RTX 4090) — referência de spec para `tupi1`
      a `tupi6` (`tupi3` medido).

17. **NVIDIA Corporation.** *GeForce RTX 4070 Family — página oficial de especificações.*
    - URL: https://www.nvidia.com/en-us/geforce/graphics-cards/40-series/rtx-4070-family/
    - **Nota:** mesma situação da RTX 4090 — Gen4 confirmado na página oficial, x16 corroborado pelas
      placas parceiras no NVIDIA Marketplace ("PCI Express 4.0 x16") — referência de spec para `poti1`
      a `poti5` (`poti2` medido).

18. **NVIDIA Corporation.** *NVIDIA L40S — página oficial de data center.*
    - URL: https://www.nvidia.com/en-us/data-center/l40s.md
    - **Nota:** especifica explicitamente "PCIe Gen4 x16: 64GB/s bidirectional" — referência de spec
      para `grace1`/`grace2` (`grace1` medido, bate exatamente).

19. **Wikipedia contributors.** *Radeon RX 7000 series.*
    - URL: https://en.wikipedia.org/wiki/Radeon_RX_7000_series
    - **Nota:** fonte **secundária**, usada apenas depois de tentativa real de encontrar uma fonte
      **oficial** da AMD e não conseguir acesso a uma página com o dado explícito. Páginas/documentos da
      AMD tentados sem sucesso em 2026-09-08: `amd.com/en/products/graphics/amd-radeon-rx-7900xt`
      (retornou conteúdo da série RX 9000, atual foco comercial da AMD, sem a tabela de especificações
      da RX 7900 XT), `amd.com/en/products/graphics/amd-radeon-rx-7900xt/specifications` (mesmo
      problema), o *Quick Setup Guide* oficial em `docs.amd.com` (confirma soquete "PCI-Express x16",
      mas não a geração), e o PDF de vendas
      `amd-radeon-rx-7900-xt-how-to-sell-competitive.pdf` (404 no momento da consulta). Diante disso, a
      Wikipedia — que deriva seu dado da especificação oficial da AMD, não é uma estimativa própria —
      lista "PCIe 4.0 x16" como interface de barramento da Radeon RX 7900 XT — referência de spec para
      `lunaris`/`sirius` (`lunaris` medido, bate exatamente, maior eficiência de pico entre as 9
      máquinas). Se uma fonte oficial da AMD com o dado explícito for localizada depois, esta referência
      deve ser substituída por ela.

20. **NVIDIA Corporation.** *Tesla K80 GPU Accelerator — Board Specification (BD-07317-001, v05).*
    - URL: https://www.nvidia.com/content/dam/en-zz/Solutions/Data-Center/tesla-product-literature/Tesla-K80-BoardSpec-07317-001-v05.pdf
    - **Nota:** especifica "PCI Express Gen3 ×16 system interface" — referência de spec para
      `hype4`/`hype5` (Tesla K80). Bate exatamente com o link real medido no `hype5` via sysfs (Gen3
      x16, 8,0 GT/s) — apesar disso, `hype5` teve a menor eficiência de pico entre as máquinas com link
      "cheio" (~57% H2D), hipótese em aberto ligada ao switch PCIe interno que a K80 compartilha entre
      suas duas GPUs físicas (ver `analysis/resultados-comparativos.md`).

21. **NVIDIA Corporation.** *Tesla K20 GPU Active Accelerator — Board Specification (BD-06499-001, v03).*
    - URL: https://www.nvidia.com/content/PDF/kepler/tesla-k20-active-bd-06499-001-v03.pdf
    - **Nota:** especifica "PCI Express Gen2 ×16 system interface" para a família GK110 (Tesla K20/K20X/
      K20m compartilham o mesmo ASIC; a variante `K20m`, passiva, é a instalada em `draco1`–`draco7`).
      Um tópico no fórum oficial de desenvolvedores NVIDIA confirma que esse limite de Gen2 é travado no
      VBIOS da placa, não um efeito do host onde ela está instalada
      (https://forums.developer.nvidia.com/t/tesla-k20-limited-to-pcie-v2-0-in-vbios/31235). Bate
      exatamente com o link real medido no `draco1` via sysfs (Gen2 x16, 5,0 GT/s) — diferente do caso
      do `beagle`, aqui a limitação é da própria placa, não da topologia do laboratório.

22. **NVIDIA Corporation.** *Tesla P100 PCIe GPU Accelerator — Product Brief (PB-08248-001, v01).*
    - URL: https://www.nvidia.com/content/dam/en-zz/Solutions/Data-Center/tesla-product-literature/NV-tesla-p100-pcie-PB-08248-001-v01.pdf
    - **Nota:** especifica "PCI Express 3.0 ×16" — referência de spec para `blaise` (Tesla P100), única
      máquina do inventário ainda sem campanha de validação executada. Registrado aqui **antes** da coleta
      real, para que a comparação nominal-vs-medido do `blaise` seja feita contra um valor já fixado de
      antemão, e não ajustado a posteriori.

23. **Wikipedia contributors.** *PCI Express.*
    - URL: https://en.wikipedia.org/wiki/PCI_Express
    - **Nota:** tabela de referência rápida de banda teórica por geração/lane (derivada da
      especificação oficial PCI-SIG, referência 3 acima), usada para a coluna "teórico aproximado" das
      tabelas de eficiência: Gen1 ×16 ≈ 4,0 GB/s; Gen2 ×16 ≈ 8,0 GB/s; Gen3 ×16 ≈ 15,75 GB/s; Gen4 ×16
      ≈ 31,5 GB/s (valores unidirecionais, útil payload, sem overhead de codificação de linha).

## Modelos de comunicação (fator K) e boas práticas de DoE citadas em aula (09/09/2026)

24. **Culler, D., Karp, R., Patterson, D., Sahay, A., Schauser, K. E., Santos, E., Subramonian, R., von Eicken, T.** *LogP: Towards a Realistic Model of Parallel Computation.* In: Proceedings of PPoPP '93, ACM, 1993, p. 1–12. DOI: 10.1145/155332.155333

    **Nota:** modelo LogP — separa overhead fixo de CPU por chamada da latência de rede. Usado, junto
    com Hockney (referência 13 acima) e van Werkhoven et al. (referência 25 abaixo), como fundamentação
    teórica do fator K (granularidade) do desenho B×M×D×K — ver `docs/historico/desenho-experimental.md`, seção
    "Granularidade (K)".

25. **van Werkhoven, B., Maassen, J., Seinstra, F. J., Bal, H. E.** *Performance models for CPU-GPU data transfers.* In: Proceedings of CCGrid 2014, IEEE, 2014. DOI: 10.1109/CCGrid.2014.16

    **Nota:** modelo `T = L + o + k·G` específico para transferências CPU-GPU (análogo ao de
    Hockney/LogP, mas voltado a esse tipo de transferência). `scripts/estimar_overhead_k.py` usa a
    mesma forma funcional, reajustando `alfa` (overhead por chamada) e `G` (custo por byte) sobre dados
    reais medidos no PCAD — os valores que os autores mediram no hardware deles não são importados
    diretamente, apenas a forma do modelo. Base do fechamento dos níveis de K em
    `docs/historico/desenho-experimental.md`, seção "Granularidade (K)".

26. **Smith, S. A., Lowenthal, D. K.** *Jigsaw: A High-Utilization, Interference-Free Job Scheduler for Fat-Tree Clusters.* In: Proceedings of the 30th International Symposium on High-Performance Parallel and Distributed Computing (HPDC '21), ACM, 2021, p. 201–213. DOI: 10.1145/3431379.3460635

    **Nota:** citado pelo Prof. Lucas Schnorr na aula de Design of Experiments (09/09/2026) como
    exemplo do erro "não controlar parâmetros importantes" — interferência de outros jobs
    compartilhando o mesmo nó. Diretamente relevante para `docs/historico/controles-e-limitacoes.md`, seção sobre
    `--exclusive`/`OverSubscribe`: nas 2 das 9 partições do PCAD sem isolamento de nó garantido por
    padrão (`cidia`, `shared`/`draco1`), esse é exatamente o risco descrito pelos autores. Complementa a
    referência 7 (Nesi & Schnorr, 2020), já citada neste projeto para a mesma preocupação.

27. **Millani, L. F., Mello Schnorr, L.** *Computation-Aware Dynamic Frequency Scaling: Parsimonious Evaluation of the Time-Energy Trade-Off Using Design of Experiments.* In: Desprez, F. et al. (eds), Euro-Par 2016: Parallel Processing Workshops, Lecture Notes in Computer Science, vol. 10104, Springer, Cham, 2017. DOI: 10.1007/978-3-319-58943-5_47

    **Nota:** apresentado pelo próprio Prof. Lucas Schnorr na aula de DoE (09/09/2026) como exemplo de
    aplicação de Design of Experiments a um problema de sistemas de computação de alto desempenho.
    Citado aqui como modelo metodológico para a abordagem de desenho fatorial deste projeto — não por um
    resultado específico reaproveitado, mas pela adequação da abordagem (mesmo autor, mesma disciplina).
