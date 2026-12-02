Feature: Autenticacion de usuarios en Deficcitto
  Como usuario registrado de Deficcitto
  Quiero iniciar y cerrar sesion de manera segura
  Para acceder a mi dashboard nutricional y proteger mi cuenta

  Scenario: Inicio de sesion exitoso con credenciales validas
    Given que estoy en la pagina de inicio de sesion
    When inicio sesion con correo "carlos@deficcitto.com" y contrasena "Carlos1234"
    Then la URL debe contener "/dashboard"
    And el saludo del dashboard debe contener "Carlos"
    And la insignia de rol debe mostrar "Usuario"

  Scenario: Inicio de sesion fallido con credenciales incorrectas
    Given que estoy en la pagina de inicio de sesion
    When inicio sesion con correo "carlos@deficcitto.com" y contrasena "ClaveIncorrecta99"
    Then debo ver el error de autenticacion "Correo o contraseña incorrectos."
    And la URL debe contener "/auth/login"

  Scenario Outline: Validacion de campos vacios o invalidos en el login
    Given que estoy en la pagina de inicio de sesion
    When envio el formulario de login con correo "<correo>" y contrasena "<contrasena>"
    Then debo ver el mensaje de validacion de login "<mensaje>"
    And la URL debe contener "/auth/login"

    Examples:
      | correo                | contrasena | mensaje                                         |
      | VACIO                 | Carlos1234 | El correo es obligatorio.                       |
      | correo-invalido       | Carlos1234 | Ingresa un correo válido.                       |
      | carlos@deficcitto.com | 123        | La contraseña debe tener al menos 6 caracteres. |

  Scenario: Cierre de sesion desde el dashboard elimina la sesion y bloquea rutas privadas
    Given que inicie sesion como "carlos@deficcitto.com" con contrasena "Carlos1234"
    When cierro sesion desde la barra superior
    Then la sesion local del navegador debe quedar cerrada
    When intento abrir directamente la ruta "/dashboard"
    Then la URL debe contener "/auth/login"
