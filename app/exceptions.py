# Actualmente, si nuestro servidor LM Studio está apagado o el proveedor
# cloud no responde, pueden producirse excepciones procedentes del SDK de OpenAI.
# No queremos que nuestros endpoints dependan directamente de las excepciones de
# un proveedor concreto, por lo que creamos nuestras propias excepciones.

# Esto nos proporciona una pequeña capa de abstracción entre nuestra aplicación
# y el proveedor LLM. Si posteriormente decidimos sustituir OpenAI SDK por otro
# cliente, nuestros endpoints no tendrán que conocer las nuevas excepciones del
# proveedor.


class LLMError(Exception):
    """Base exception for LLM-related errors."""


class LLMConnectionError(LLMError):
    """The LLM provider could not be reached."""


class LLMTimeoutError(LLMError):
    """The LLM provider exceeded the request timeout."""


class LLMResponseError(LLMError):
    """The LLM returned an invalid response."""


class LLMProviderError(LLMError):
    """The LLM provider returned an error."""


class TaskRoutingError(Exception):
    """Base exception for task routing errors."""


class UnsupportedTaskError(TaskRoutingError):
    """No handler is available for the requested task."""
