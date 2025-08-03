#!/bin/bash
export MODEL_NAME=BestClassifier MODEL_VERSION=1
uvicorn app:app --reload
