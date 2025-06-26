#!/bin/bash
export MODEL_NAME=BestClassifier MODEL_VERSION=2
uvicorn app:app --reload
