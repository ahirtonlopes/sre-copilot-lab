# RB-06 Disco cheio

**Sintomas:** erros de escrita, `no space left on device`, pods em `Evicted`; uso de disco acima de 90%.

1. Identifique o volume e o diretório que mais cresceu.
2. Verifique rotação de logs e arquivos temporários.
3. Libere espaço com segurança (logs antigos) e só depois amplie o volume.
4. Crie alerta de disco acima de 80%.

**Não faça:** apagar dados do banco para liberar espaço.
