Feature: Application Smoke Check
  Scenario: Verify test environment is configured
    Given the project environment is initialized
    Then the test runner executes successfully
