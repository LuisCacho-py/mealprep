Feature: Control de acceso por roles y permisos
  Como sistema multi-rol de Deficcitto
  Quiero restringir la gestion de usuarios unicamente a administradores
  Para proteger la informacion administrativa frente a usuarios estandar

  Scenario: Usuario estandar no ve enlace Admin y recibe 403 al navegar a administracion
    Given que inicie sesion como "carlos@deficcitto.com" con contrasena "Carlos1234"
    Then el enlace de administracion no debe ser visible
    When intento abrir directamente la ruta "/admin/usuarios"
    Then la URL debe contener "/403"
    And la pagina de acceso denegado debe mostrar "Acceso denegado"

  Scenario: Administrador visualiza el enlace Admin y accede a la gestion de usuarios
    Given que inicie sesion como "admin@deficcitto.com" con contrasena "Admin1234"
    Then la insignia de rol debe mostrar "Administrador"
    And el enlace de administracion debe ser visible
    When accedo al panel de gestion de usuarios desde la barra superior
    Then la URL debe contener "/admin/usuarios"
    And el titulo del panel administrativo debe ser "Gestión de Usuarios"
    And la tabla de usuarios debe mostrar al menos 2 registros
