class BusinessError(Exception):
    """Base for errors that each adapter translates to HTML, JSON or console output."""

    code = "business_error"
    message = "No se pudo completar la operación."

    def __init__(self, message: str | None = None) -> None:
        super().__init__(message or self.message)


class SingleUserNotFound(BusinessError):
    code = "single_user_not_found"
    message = "No existe el usuario de la aplicación. Ejecuta `postulatrack seed` para crearlo."
