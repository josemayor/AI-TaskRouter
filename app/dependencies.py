from typing import Annotated, cast

from fastapi import Depends, Request

from app.core.classifier import IntentClassifier


def get_classifier(request: Request) -> IntentClassifier:
    return cast(
        IntentClassifier,
        request.app.state.classifier,
    )


ClassifierDep = Annotated[
    IntentClassifier,
    Depends(get_classifier),
]
