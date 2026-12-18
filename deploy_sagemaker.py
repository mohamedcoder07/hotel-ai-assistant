# Déploie un modèle d'analyse de sentiment sur SageMaker.
# À lancer UNE FOIS, dans AWS CloudShell (pas dans l'application) :
#   pip install "sagemaker<3"
#   python deploy_sagemaker.py
from sagemaker.huggingface import HuggingFaceModel
from sagemaker.serverless import ServerlessInferenceConfig

ROLE = "arn:aws:iam::VOTRE_ID:role/VOTRE_ROLE_SAGEMAKER"

model = HuggingFaceModel(
    role=ROLE,
    env={
        "HF_MODEL_ID": "lxyuan/distilbert-base-multilingual-cased-sentiments-student",
        "HF_TASK": "text-classification",
    },
    transformers_version="4.37.0",
    pytorch_version="2.1.0",
    py_version="py310",
)

# Serverless : on ne paie que quand l'endpoint est appelé
model.deploy(
    endpoint_name="hotel-sentiment",
    serverless_inference_config=ServerlessInferenceConfig(memory_size_in_mb=3072, max_concurrency=2),
)

# Pour tout arrêter après la démo : console SageMaker > Inférence >
# Points de terminaison > hotel-sentiment > Supprimer.
