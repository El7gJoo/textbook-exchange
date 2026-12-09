from behave import then, when


@when('the student filters books by condition "{condition}"')
def step_filter_by_condition(context, condition):
    context.response = context.client.get(f"/filter/condition?condition={condition}")


@then('the filter results should include book title "{title}"')
def step_filter_includes_book(context, title):
    assert context.response.status_code == 200
    assert title.encode("utf-8") in context.response.data


@then('the filter results should not include book title "{title}"')
def step_filter_excludes_book(context, title):
    assert context.response.status_code == 200
    assert title.encode("utf-8") not in context.response.data
