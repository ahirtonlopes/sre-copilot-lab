# Exemplo didático (Aula 3): usa só o provider "local", então não precisa de nuvem nem de custo.
# Cenário: um PR que muda o padrão de variáveis do serviço e reintroduz o incidente do curso.
terraform {
  required_version = ">= 1.5"
  required_providers {
    local = {
      source  = "hashicorp/local"
      version = "~> 2.5"
    }
  }
}

variable "db_pool_size" {
  description = "Tamanho do pool de conexões do checkout-service com o banco."
  type        = number
  default     = 20
}

resource "local_file" "checkout_env" {
  filename = "${path.module}/out/checkout.env"
  content  = "DB_POOL_SIZE=${var.db_pool_size}\n"
}
