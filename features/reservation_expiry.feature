Feature: Unconfirmed reservation expiration after 48 hours
  As a seller
  I want an unconfirmed reservation to expire after 48 hours
  So that my book becomes available again if the buyer does not complete the purchase

  Scenario: Reservation expires after 48 hours and book becomes available
    Given a seller has a reserved book with an active reservation created 49 hours ago
    When the 48-hour reservation expiry check runs
    Then the reservation status should be "expired"
    And the book status should be "available"
