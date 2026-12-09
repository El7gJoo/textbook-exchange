Feature: Edit Book Listing
  As a book seller
  I want to edit my book listing details
  So that buyers see accurate information and pricing

  Scenario: Owner successfully edits their book listing
    Given I am logged in as a seller with an existing book listing
    When I submit updated details for my book listing
    Then the book listing should reflect the updated information

  Scenario: Non-owner cannot edit someone else's book listing
    Given a book listing owned by another seller exists
    And I am logged in as a different user
    When I attempt to edit that book listing
    Then the edit request should be rejected with a forbidden error

  Scenario: Editing a book listing with an invalid price fails
    Given I am logged in as a seller with an existing book listing
    When I submit a negative price for my book listing
    Then the edit request should fail with a validation error