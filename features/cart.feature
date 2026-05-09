Feature: Shopping Cart
  As a logged-in user
  I want to manage items in my shopping cart
  So that I can control what I purchase

  Background:
    Given I am logged in

  @self-healing
  Scenario: TC04 - Add to cart with broken locator
    When I add the backpack to cart using broken locator
    Then the cart badge should show "1"
    And the remove button should be visible

  @self-healing
  Scenario: TC05 - Navigate to cart using broken locator
    Given I have added the backpack to the cart
    When I navigate to the cart using broken locator
    Then I should be on the cart page
    And the cart should contain 1 item

  Scenario: TC06 - Remove item from cart
    Given I have added the backpack to the cart
    And I am on the cart page
    When I remove the backpack from the cart
    Then the cart should be empty

  Scenario: TC07 - Cart badge shows count of multiple items
    When I add 2 products to the cart
    Then the cart badge should show "2"

  Scenario: TC18 - Cart persists after page refresh
    Given I have added the backpack to the cart
    When I refresh the page
    Then the cart badge should show "1"

  Scenario: TC19 - Continue shopping returns to inventory page
    Given I have added the backpack to the cart
    And I am on the cart page
    When I click continue shopping
    Then I should be on the inventory page

  @self-healing
  Scenario: TC20 - Checkout button with broken locator
    Given I have added the backpack to the cart
    And I am on the cart page
    When I click the checkout button using broken locator
    Then I should be on the checkout info page

  Scenario: TC21 - Empty cart has no badge
    Then the cart should have no badge
