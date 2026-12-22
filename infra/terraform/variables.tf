variable "kubeconfig_path" {
  description = "Chemin vers le fichier kubeconfig du cluster cible (k3s / minikube)."
  type        = string
  default     = "~/.kube/config"
}

variable "namespace" {
  description = "Namespace Kubernetes pour TaskSec."
  type        = string
  default     = "tasksec-staging"
}

variable "environment" {
  description = "Nom de l'environnement (staging ou production)."
  type        = string
  default     = "staging"
}

variable "backend_image" {
  description = "Image du backend (préférer une référence par digest @sha256:...)."
  type        = string
  default     = "ghcr.io/raniaelghana29-dotcom/devsecops-cicd-pipeline/backend:1.0.0"
}

variable "frontend_image" {
  description = "Image du frontend (préférer une référence par digest @sha256:...)."
  type        = string
  default     = "ghcr.io/raniaelghana29-dotcom/devsecops-cicd-pipeline/frontend:1.0.0"
}
