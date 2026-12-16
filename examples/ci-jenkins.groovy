pipeline {
  agent any
  stages {
    stage('DeadLink') {
      steps { sh 'pip install -e . pytest && pytest -q' }
    }
  }
}
