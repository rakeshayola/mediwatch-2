from mlflow.tracking import MlflowClient


client = MlflowClient()
experiment = client.get_experiment_by_name("mediwatch_model_evaluation")

print(f"Experiment ID: {experiment}")

if experiment and experiment.lifecycle_stage == "deleted":
    client.delete_experiment(experiment.experiment_id)
    print(f"Permanently deleted experiment with ID {experiment.experiment_id}")
else:
    print("Experiment is not deleted or does not exist.")
    

