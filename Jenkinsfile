pipeline {
    agent any

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    python3 -m venv .venv
                    .venv/bin/pip install --upgrade pip
                    .venv/bin/pip install -r requirements.txt
                '''
            }
        }

        stage('Syntax Verification') {
            steps {
                sh '''
                    find src tests -name "*.py" -exec .venv/bin/python -m py_compile {} +
                '''
            }
        }

        stage('Run Unit Tests') {
            steps {
                sh '''
                    .venv/bin/python -m unittest discover -s tests -v
                '''
            }
        }
    }

    post {
        success {
            echo 'CI Pipeline Passed: Dependencies installed, syntax verified, and unit tests green.'
        }
        failure {
            echo 'CI Pipeline Failed: Check console output for syntax or unit test errors.'
        }
    }
}