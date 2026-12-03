output "pet_name" {
  description = "random_pet 生成的随机名"
  value       = random_pet.demo.id
}

output "greeting_file" {
  description = "local_file 写出的文件路径"
  value       = local_file.greeting.filename
}
