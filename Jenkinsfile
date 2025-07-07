pipeline {
    agent {
        kubernetes {
            label 'jenkins-microk8s'
            yaml """
apiVersion: v1
kind: Pod
spec:
  containers:
    - name: make
      image: alpine:3.20
      command:
        - cat
      tty: true
      volumeMounts:
        - name: docker-socket
          mountPath: /var/run/docker.sock
    - name: kubectl
      image: alpine:3.20
      command:
        - cat
      tty: true
      volumeMounts:
        - name: kubeconfig
          mountPath: /root/.kube/config
  volumes:
    - name: docker-socket
      hostPath:
        path: /var/run/docker.sock
    - name: kubeconfig
      hostPath:
        path: /home/ubuntu/.kube/config
"""
        }
    }

    environment {
        REGISTRY = "localhost:32000"
        IMAGE_NAME = "my-app"
        IMAGE_TAG = "${BUILD_NUMBER}"
        RELEASE_NAME = "my-app"
        CHART_PATH = "deploy/helm/my-app"
    }

    stages {
        stage('Checkout') {
            steps {
                checkout([$class: 'GitSCM',
                    branches: [[name: '*/main']],
                    userRemoteConfigs: [[
                        url: 'https://github.com/rakeshayola/mediwatch-2.git',
                        credentialsId: 'github_pat'
                    ]]
                ])
            }
        }

        stage('Build and Push Image with Make') {
            steps {
                container('make') {
                    script {
                        echo "✅ Installing make and docker-cli"
                        sh 'apk add --no-cache make docker-cli'

                        echo "✅ Building and pushing image with make"
                        sh "make build-api VERSION=${BUILD_NUMBER}"
                    }
                }
            }
        }

        stage('Install kubectl and Helm') {
            steps {
                container('kubectl') {
                    script {
                        echo "✅ Installing kubectl"
                        sh '''
                        # Install curl if not already present
                        apk add --no-cache curl

                        # Download and install kubectl
                        curl -LO https://storage.googleapis.com/kubernetes-release/release/$(curl -s https://storage.googleapis.com/kubernetes-release/release/stable.txt)/bin/linux/amd64/kubectl
                        chmod +x ./kubectl
                        mv ./kubectl /usr/local/bin/kubectl

                        # Verify kubectl installation
                        kubectl version --client
                        '''

                        echo "✅ Installing Helm"
                        sh '''
                        curl https://get.helm.sh/helm-v3.8.2-linux-amd64.tar.gz -o /tmp/helm.tar.gz
                        tar -xvzf /tmp/helm.tar.gz -C /tmp
                        mv /tmp/linux-amd64/helm /usr/local/bin/helm

                        # Verify Helm installation
                        helm version
                        '''
                        
                        echo "✅ Verifying MicroK8s connectivity"
                        sh 'kubectl get nodes'
                    }
                }
            }
        }

        stage('Deploy with Helm') {
            steps {
                container('kubectl') {
                    script {
                        echo "✅ Deploying with Helm"
                        sh """
                        helm upgrade --install ${RELEASE_NAME} ${CHART_PATH} \\
                            --set image.repository=${REGISTRY}/${IMAGE_NAME} \\
                            --set image.tag=${IMAGE_TAG}
                        """
                    }
                }
            }
        }
    }

    post {
        success {
            echo "✅ Build ${BUILD_NUMBER}: Image pushed and deployed via Helm to MicroK8s successfully."
        }
        failure {
            echo "❌ Build ${BUILD_NUMBER} failed during build or deployment."
        }
    }
}
