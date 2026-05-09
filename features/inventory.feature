Feature: Inventory
  As a logged-in user
  I want to browse and sort products on the inventory page
  So that I can find what I want to buy

  Background:
    Given I am logged in

  Scenario: TC12 - Inventory page shows six products
    Then I should see 6 products on the inventory page

  @self-healing
  Scenario: TC13 - Sort products by name A to Z
    When I sort products by "Name (A to Z)"
    Then products should be sorted alphabetically A to Z

  @self-healing
  Scenario: TC14 - Sort products by name Z to A
    When I sort products by "Name (Z to A)"
    Then products should be sorted alphabetically Z to A

  @self-healing
  Scenario: TC15 - Sort products by price low to high
    When I sort products by "Price (low to high)"
    Then products should be sorted by price ascending

  @self-healing
  Scenario: TC16 - Sort products by price high to low
    When I sort products by "Price (high to low)"
    Then products should be sorted by price descending

  Scenario: TC17 - Clicking a product navigates to its detail page
    When I click on the first product
    Then I should be on the product detail page
    And the detail page product name should match
