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
   CoV observado no piloto — ver `docs/metricas.md`, seção "Número de
   repetições".

10. **Georges, A., Buytaert, D., Eeckhout, L.** *Statistically Rigorous Java Performance Evaluation.* In: Proceedings of OOPSLA, 2007. DOI: 10.1145/1297027.1297033. URL: https://www2.ccs.neu.edu/racket/Performance/andy-georges-paper.pdf

    **Nota:** referência que justifica a prática, adotada a partir de
    2026-09-07 e implementada em `analysis/analisar_campanhas.py`, de
    reportar o intervalo de confiança de 95% calculado sobre os dados
    **reais** de cada campanha formal (não apenas uma projeção feita a
    partir de um piloto de outra máquina) — ver `docs/metricas.md`, seção
    "Número de repetições". Essa verificação retroativa mostrou que a
    campanha formal do `cidia` não atinge a meta de precisão de 5% em 7 das
    20 condições medidas, o que motivou a correção metodológica.

11. **Kalibera, T., Jones, R.** *Rigorous Benchmarking in Reasonable Time.* In: Proceedings of ISMM (International Symposium on Memory Management), 2013. DOI: 10.1145/2464157.2464160.

12. **Bailey, D. H.** *Twelve Ways to Fool the Masses When Giving Performance Results on Parallel Computers.* Supercomputing Review, 1991. URL: https://www.davidhbailey.com/dhbpapers/twelve-ways.pdf

13. **Hockney, R. W.** *The Communication Challenge for MPP: Intel Paragon and Meiko CS-2.* Parallel Computing, v. 20, n. 3, p. 389–398, 1994. DOI: 10.1016/0167-8191(94)90171-6.
