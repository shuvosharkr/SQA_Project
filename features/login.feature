Feature: Login
  As a SauceDemo user
  I want to authenticate via the login page
  So that I can access the product catalogue

  @self-healing
  Scenario: TC01 - Valid login with broken locators
    Given I am on the login page
    When I log in with valid credentials using broken locators
    Then I should be on the inventory page

  Scenario: TC02 - Invalid credentials show error message
    Given I am on the login page
    When I enter username "wrong_user" and password "wrong_pass"
    And I click the login button
    Then I should see an error message

  Scenario: TC03 - Empty fields show validation error
    Given I am on the login page
    When I click the login button
    Then I should see a validation error containing "username"

  Scenario: TC08 - Locked out user shows error
    Given I am on the login page
    When I enter username "locked_out_user" and password "secret_sauce"
    And I click the login button
    Then I should see an error message containing "locked out"

  Scenario: TC09 - Login page title is Swag Labs
    Given I am on the login page
    Then the page title should be "Swag Labs"

  Scenario: TC10 - Login page URL matches base URL
    Given I am on the login page
    Then the page URL should match the base URL

  Scenario: TC11 - Login fields are visible on page load
    Given I am on the login page
    Then the username and password fields should be visible
