Feature: Seller deletes a book listing

  Scenario: Seller deletes their own listing
    Given a logged-in seller with a book listing
    When the seller deletes their own listing
    Then the listing is removed successfully

  Scenario: Non-owner is forbidden from deleting someone else's listing
    Given a book listing owned by another seller
    When another student attempts to delete that listing
    Then the delete request is forbidden with status 403

  Scenario: Deleting a non-existent listing returns 404
    Given a logged-in student
    When the student attempts to delete a non-existent listing
    Then the delete request returns status 404