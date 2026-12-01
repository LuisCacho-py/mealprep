Feature: Gestion y consulta de planes de comidas
  Como usuario autenticado en Deficcitto
  Quiero navegar entre pestanas, crear planes con ingredientes, buscarlos y ver su detalle
  Para organizar mi alimentacion diaria

  Scenario: Navegacion entre pestanas principales del dashboard
    Given que inicie sesion como "carlos@deficcitto.com" con contrasena "Carlos1234"
    When selecciono la pestana "crear" del dashboard
    Then la pestana "crear" debe estar activa
    When selecciono la pestana "planes" del dashboard
    Then la pestana "planes" debe estar activa

  Scenario: Crear un nuevo plan con nombre, descripcion e ingrediente y verlo en la lista
    Given que inicie sesion como "carlos@deficcitto.com" con contrasena "Carlos1234"
    When creo un plan unico con base "Menu E2E Pollo", descripcion "Plan generado en prueba de sistema" e ingrediente "pollo"
    Then la pestana "planes" debe estar activa
    When busco el plan recien creado en la lista de planes
    Then el plan recien creado debe aparecer en los resultados

  Scenario: Buscar un plan existente y abrir su vista de detalle
    Given que inicie sesion como "carlos@deficcitto.com" con contrasena "Carlos1234"
    When busco el plan "Desayuno proteico" en la lista de planes
    Then el plan "Desayuno proteico" debe aparecer en los resultados
    When abro el detalle del plan "Desayuno proteico"
    Then la URL debe contener "/dashboard/planes/"
    And el detalle del plan debe mostrar el titulo "Desayuno proteico"
    And la seccion de archivos adjuntos debe ser visible
