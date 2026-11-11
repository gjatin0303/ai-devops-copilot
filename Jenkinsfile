// CI/CD for the copilot itself: test -> build -> push -> deploy
pipeline {
  agent any
  environment {
    IMAGE = "ai-devops-copilot"
    TAG   = "${env.BUILD_NUMBER}"
  }
  stages {
    stage('Test') {
      steps {
        sh '''
          python3 -m venv .venv && . .venv/bin/activate
          pip install -q -r requirements-dev.txt
          pytest -q
        '''
      }
    }
    stage('Build Image') {
      steps { sh 'docker build -t $IMAGE:$TAG -t $IMAGE:latest .' }
    }
    stage('Deploy') {
      when { branch 'main' }
      steps {
        withCredentials([string(credentialsId: 'openai-api-key', variable: 'OPENAI_API_KEY')]) {
          sh '''
            docker rm -f copilot || true
            docker run -d --name copilot -p 8000:8000 -e OPENAI_API_KEY=$OPENAI_API_KEY $IMAGE:$TAG
          '''
        }
      }
    }
  }
  post {
    always { sh 'docker image prune -f || true' }
  }
}
