# RB-08 Cache frio e debandada de requisições

**Sintomas:** pico de carga no banco logo após reinício ou expiração em massa do cache; muitos `cache miss`; latência alta por alguns minutos.

1. Confirme o aumento de `cache miss` e o horário.
2. Aqueça o cache de forma gradual e use expiração com variação aleatória.
3. Limite a concorrência para o banco enquanto o cache aquece.

**Não faça:** reiniciar o cache repetidamente.
