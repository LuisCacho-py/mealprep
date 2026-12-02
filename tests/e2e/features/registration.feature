Feature: Registro de nuevos usuarios en Deficcitto
  Como visitante sin cuenta
  Quiero registrarme con mis datos y objetivo nutricional
  Para empezar a crear y consultar mis planes de comidas

  Scenario: Navegacion desde login hacia el formulario de registro
    Given que estoy en la pagina de inicio de sesion
    When hago clic en el enlace para registrarme
    Then la URL debe contener "/auth/register"
    And debe verse el titulo del formulario "Crea tu cuenta"

  Scenario: Registro exitoso de un usuario nuevo con correo unico
    Given que estoy en la pagina de registro
    When registro un usuario nuevo llamado "Jorge E2E" con objetivo "deficit" y contrasena "Seguro1234"
    Then la URL debe contener "/dashboard"
    And el saludo del dashboard debe contener "Jorge E2E"

  Scenario: Error de validacion cuando las contrasenas no coinciden
    Given que estoy en la pagina de registro
    When completo el registro para "Usuario Prueba" con contrasena "Seguro1234" y confirmacion "OtraClave99"
    Then debo ver el error de registro "Las contraseñas no coinciden."
    And la URL debe contener "/auth/register"
