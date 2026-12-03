terraform {
  required_version = ">= 1.5.0"

  required_providers {
    local = {
      source  = "hashicorp/local"
      version = "~> 2.5"
    }
    random = {
      source  = "hashicorp/random"
      version = "~> 3.6"
    }
    alicloud = {
      source  = "aliyun/alicloud"
      version = "~> 2.0"
    }
  }
}

# 生成一个随机名字，演示 provider 之间的依赖
resource "random_pet" "demo" {
  separator = "-"
}

# 把随机名字写进本地文件，演示资源属性引用与变更检测
resource "local_file" "greeting" {
  filename = "${path.module}/output/hello.txt"
  content  = "Hello from Terraform! pet name = ${random_pet.demo.id}"

  # 依赖由引用自动推导，depends_on 通常不用写
  depends_on = [random_pet.demo]
}
