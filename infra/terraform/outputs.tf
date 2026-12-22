output "namespace" {
  description = "Namespace créé pour TaskSec."
  value       = kubernetes_namespace_v1.tasksec.metadata[0].name
}

output "configmap_name" {
  description = "Nom de la ConfigMap applicative."
  value       = kubernetes_config_map_v1.app_config.metadata[0].name
}
