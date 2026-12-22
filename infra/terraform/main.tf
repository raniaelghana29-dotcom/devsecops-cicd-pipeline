resource "kubernetes_namespace_v1" "tasksec" {
  metadata {
    name = var.namespace
    labels = {
      "app.kubernetes.io/part-of"                      = "tasksec"
      "environment"                                    = var.environment
      "pod-security.kubernetes.io/enforce"             = "restricted"
      "pod-security.kubernetes.io/enforce-version"     = "latest"
      "pod-security.kubernetes.io/warn"                = "restricted"
      "pod-security.kubernetes.io/audit"               = "restricted"
    }
  }
}

resource "kubernetes_config_map_v1" "app_config" {
  metadata {
    name      = "tasksec-config"
    namespace = kubernetes_namespace_v1.tasksec.metadata[0].name
  }
  data = {
    APP_ENV         = var.environment
    APP_VERSION     = "1.0.0"
    ALLOWED_ORIGINS = "https://tasksec.local"
  }
}

resource "kubernetes_network_policy_v1" "default_deny" {
  metadata {
    name      = "default-deny-ingress"
    namespace = kubernetes_namespace_v1.tasksec.metadata[0].name
  }
  spec {
    pod_selector {}
    policy_types = ["Ingress"]
  }
}

resource "kubernetes_network_policy_v1" "allow_frontend_to_backend" {
  metadata {
    name      = "allow-frontend-to-backend"
    namespace = kubernetes_namespace_v1.tasksec.metadata[0].name
  }
  spec {
    pod_selector {
      match_labels = {
        app = "tasksec-backend"
      }
    }
    policy_types = ["Ingress"]
    ingress {
      from {
        pod_selector {
          match_labels = {
            app = "tasksec-frontend"
          }
        }
      }
      ports {
        port     = "8000"
        protocol = "TCP"
      }
    }
  }
}
