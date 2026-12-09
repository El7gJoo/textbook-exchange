Feature: Buyer cancels a textbook reservation
  As a buyer
  I want to cancel my active reservation on a textbook
  So that the book becomes available again for other students

  Scenario: Buyer cancels their active reservation successfully
    Given a buyer has an active reservation on a textbook
    When the buyer cancels that reservation
    Then the reservation status becomes "cancelled" and the book status becomes "available"

  Scenario: Another student cannot cancel someone else's reservation
    Given a buyer has an active reservation on a textbook
    When a different student tries to cancel that reservation
    Then the cancellation is forbidden with status 403
