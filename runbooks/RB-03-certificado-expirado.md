# RB-03 Certificado TLS expirado

**Sintomas:** erro 100% em chamadas a um parceiro ou serviço específico, começando em horário exato; logs com `x509: certificate has expired`; **sem deploy relacionado**; demais serviços saudáveis.

1. Confirme a mensagem de certificado expirado e o domínio afetado.
2. Verifique a data de expiração do certificado (`openssl s_client`) e quem é o dono dele.
3. Renove ou troque o certificado seguindo o processo do dono (equipe de plataforma ou o parceiro).
4. Valide com uma chamada de teste e acompanhe a taxa de erro por 15 minutos.
5. Crie alerta de expiração com 30, 14 e 7 dias de antecedência.

**Não faça:** desligar a verificação de certificado para "destravar" (vira incidente de segurança).
