# Terraform de exemplo

Aula 3. Só o provider `local`: gera um arquivo `out/checkout.env` com `DB_POOL_SIZE`.

```bash
cd infra/terraform
terraform init
terraform plan -out=tfplan
terraform show -json tfplan > plan.json
```

O agente lê o `plan.json` e comenta no PR. Troque `db_pool_size` de 20 para 5 em um PR para ver o agente
apontar o risco que o curso já mostrou. O pipeline continua sendo quem valida.

> Este exemplo ainda não foi executado: o Terraform não estava instalado no ambiente em que o esqueleto foi montado.
