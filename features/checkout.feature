Feature: Checkout
  As a logged-in user with items in my cart
  I want to complete the checkout process
  So that I can purchase my selected items

  Background:
    Given I am logged in
    And I have added the backpack to the cart
    And I am on the cart page
    And I proceed to checkout

  @self-healing
  Scenario: TC22 - Checkout info form with broken locators
    When I fill the checkout form using broken locators with first name "Jane" last name "Doe" zip "90210"
    Then I should be on the checkout overview page

  Scenario: TC23 - Missing first name shows validation error
    When I submit the checkout form with last name "Doe" and zip "90210"
    And I click continue
    Then I should see a checkout error containing "first name"

  Scenario: TC24 - Missing last name shows validation error
    When I submit the checkout form with first name "Jane" and zip "90210"
    And I click continue
    Then I should see a checkout error containing "last name"

  Scenario: TC25 - Missing zip shows validation error
    When I submit the checkout form with first name "Jane" and last name "Doe"
    And I click continue
    Then I should see a checkout error containing "postal"

  Scenario: TC26 - Checkout overview shows correct item and price
    When I fill the checkout form with first name "Jane" last name "Doe" zip "90210"
    And I click continue
    Then I should be on the checkout overview page
    And the overview should show "Backpack" at "$29.99"

  @self-healing
  Scenario: TC27 - Complete purchase shows confirmation
    When I fill the checkout form with first name "Jane" last name "Doe" zip "90210"
    And I click continue
    And I click finish using broken locator
    Then I should see the order confirmation message
