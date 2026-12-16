# C# / .NET rules

Applies to `.cs` files. Run the rules in `general.md` as well.

C# files fall into three kinds, identified by folder and name. Rules in "All C# files" apply to every kind; the later sections add rules for one kind only.

- **Model classes**: DTOs, request/response records, entities (typically under `Models/`, `Dtos/`, `Entities/`)
- **Controllers**: classes ending `Controller` (typically under `Controllers/`)
- **AppCode / Utilities**: services, helpers and other shared code (typically under `AppCode/`, `Utilities/`, `Services/`)

Severity key: **Block** (absolutely must change), **Warn** (must change), **Suggest** (should change), **Pref** (could change). See "Severity levels" in `SKILL.md`.

## Contents

- **All C# files**
  - CS-01 Using structure (Warn)
  - CS-02 Code is real estate (Warn)
  - CS-03 XML doc comments (Warn)
  - CS-04 Braces on if, for, foreach and while (Warn)
  - CS-05 Expression-bodied members (Warn)
  - CS-06 Keep the original exception (Block)
  - CS-07 async/await, not ContinueWith (Warn)
  - CS-08 Catch blocks log (Block)
  - CS-09 Newer C# syntax, where the project supports it (Pref)
  - CS-10 Regions (Pref)
  - CS-11 String interpolation, not concatenation (Warn)
  - CS-12 Explicit types, not var (Warn)
- **Model classes**
- **Controllers**
  - CTRL-01 Route attribute (Block)
  - CTRL-02 Endpoint attributes (Block)
  - CTRL-03 Public methods only (Warn)
  - CTRL-04 Unit test for every action (Block)
  - CTRL-05 Thin controllers (Warn)
- **AppCode / Utilities**
  - APP-01 Unit test for every public method (Block)

---

# All C# files

## CS-01 Using structure (Warn)

The C# equivalent of FE-01. `using` statements sit at the top of the file in labelled groups, in this order, with one blank line between groups:

1. `// External Components`: framework and third-party namespaces (`System.*`, `Microsoft.*`, NuGet packages such as `Npgsql`, `Dapper`)
2. `// Internal Components`: namespaces from within the solution

Within each group, sort alphabetically (case-insensitive) by namespace.

Bad:
```csharp
using MealPlanner.Api.Services;
using Microsoft.AspNetCore.Mvc;
using System.Text.Json;
using MealPlanner.Api.Models;
```

Good:
```csharp
// External Components
using Microsoft.AspNetCore.Mvc;
using System.Text.Json;

// Internal Components
using MealPlanner.Api.Models;
using MealPlanner.Api.Services;
```

Why: a consistent structure makes it obvious at a glance what a file depends on.

---

## CS-02 Code is real estate (Warn)

Same rule as FE-02. SonarCloud is licensed per line of code analysed, so unnecessary lines cost money.

- Maximum line length is **120 characters, not counting indentation**.
- Collapse a construct onto one line when the result fits within 120 characters.
- When it does not fit, pack as much as fits on each line rather than putting one item per line.
- Exception: a line may run to **130 characters** (not counting indentation) when the overflow is a single unbreakable item, such as a long string literal, URL or log message, and splitting it would add lines. Anything over 130 must be split onto a new line regardless. Long regular expressions are also exempt from the 130 cap, provided the pattern is moved into a named constant, e.g. `const EMAIL_PATTERN = /.../;`, rather than written inline.
- Applies to method signatures, constructor parameters, positional record parameters, object and collection initialisers, and method calls.
- A line that is long because of a description attribute, e.g. `[property: Description("...")] string Description` in a record, cannot sensibly be split. Do not suggest splitting it: the fix is to move the text into a `/// <param>` comment (CS-03), which also takes it out of the line count.
- Also applies to comments, including `///` XML doc comments: put `<summary>` and its text on the same line, and pack the text up to the limit rather than wrapping early.
- Braces are not a target for condensing. Opening `{` for namespaces, classes, methods, properties with bodies and control blocks (`if`, `foreach`, `try` etc.) stays on its own line, in standard C# style. Inline braces are fine where the whole construct fits on one line: initialisers, auto-properties (`{ get; set; }`) and short lambdas.
- These rules take precedence over formatter defaults (`dotnet format`, `.editorconfig`, IDE auto-format). Flag conflicting settings rather than following them.

Bad (6 lines):
```csharp
public RecipeService(
    IRecipeRepository repository,
    ILogger<RecipeService> logger,
    IMapper mapper)
{
```

Good (2 lines):
```csharp
public RecipeService(IRecipeRepository repository, ILogger<RecipeService> logger, IMapper mapper)
{
```

Exception: object initialisers inside a method body keep **one property per line**, in both Controllers and AppCode / Utilities. Setting up a new object reads more clearly as a list, so do not flag these. Constructor calls with positional arguments (`new RecipeSummaryDto(r.Id, r.Name, ...)`) are not initialisers and are still condensed.

Correct as is:
```csharp
var recipe = new Recipe
{
    Id = Guid.NewGuid(),
    CreatedAt = now,
    CreatedBy = CurrentUser,
};
```

Bad (5 lines):
```csharp
var items = await ordered
    .Skip((page - 1) * pageSize)
    .Take(pageSize)
    .Select(r => new RecipeSummaryDto(r.Id, r.Name, r.Cuisine, r.Steps.Count, r.Description))
    .ToListAsync(ct);
```

Good (2 lines):
```csharp
var items = await ordered.Skip((page - 1) * pageSize).Take(pageSize)
    .Select(r => new RecipeSummaryDto(r.Id, r.Name, r.Cuisine, r.Steps.Count, r.Description)).ToListAsync(ct);
```

Bad (7 lines):
```csharp
public record NutritionTargetDto(
    Nutrient Nutrient,
    TargetDirection Direction,
    double AmberLimit,
    double RedLimit,
    IReadOnlyList<MealType> MealTypes,
    IReadOnlyList<Guid> PersonIds);
```

Good (2 lines):
```csharp
public record NutritionTargetDto(Nutrient Nutrient, TargetDirection Direction, double AmberLimit, double RedLimit,
    IReadOnlyList<MealType> MealTypes, IReadOnlyList<Guid> PersonIds);
```

Bad (4 lines):
```csharp
/// <summary>
/// The targets a new plan for a household starts with: those of the latest plan for the same
/// household that has any. Empty, with no source, when there is none.
/// </summary>
```

Good (2 lines):
```csharp
/// <summary>The targets a new plan for a household starts with: those of the latest plan for the same household
/// that has any. Empty, with no source, when there is none.</summary>
```

Why: fewer billable lines, and denser code is quicker to scan once the team is used to it. Comment lines are not billed by SonarCloud, so for comments the reason is readability and consistency.

---

## CS-03 XML doc comments (Warn)

Use `///` XML doc comments on:

- every model class, DTO and record
- every controller action method
- every public method in AppCode / Utilities classes

Each needs a `<summary>`. Methods also need a `<param name="...">` for each parameter, and a `<returns>` that says what comes back if they return a value or object (including `Task<T>`). `void` and plain `Task` methods have no `<returns>`. Flag empty `<returns></returns>` tags: remove them on `void` methods, fill them in on everything else. Use `<param>` instead of `[Description("...")]` attributes on parameters: flag any `[Description]` on a parameter, including `[property: Description("...")]` on positional record parameters, and move its text into a `<param>`. For the comments to reach Swagger, the API project needs `<GenerateDocumentationFile>true</GenerateDocumentationFile>` in its `.csproj`. Properties and positional record parameters only need their own comment where the name does not explain itself (units, ranges, defaults, special cases). Private and internal methods do not need `///` comments; a short `//` comment is enough where the logic is not obvious.

Bad:
```csharp
public record MealPlanEventDto(DateTime Timestamp, EventLevel Level, string Message);
```

Good:
```csharp
/// <summary>An entry in a meal plan's activity log.</summary>
public record MealPlanEventDto(DateTime Timestamp, EventLevel Level, string Message);
```

Why: these show up as tooltips in Visual Studio and Rider for anyone calling the code, and in generated API docs (Swagger), so they explain the code where it is used, not just where it is written.

---

## CS-04 Braces on if, for, foreach and while (Warn)

When the body is a single statement, leave out the braces and put the statement on the next line, indented. When the body has more than one statement, use braces, each on its own line.

A short, simple single statement can sit on the same line as the condition, typically a guard clause such as `if (recipe is null) return NotFound();`. If the combined line is long or does more than one thing, split it as above.

Bad:
```csharp
foreach (var term in terms)
{
    query = query.Where(RecipesUtilities.MatchesTerm(term));
}

if (recipe is null)
{
    return NotFound();
}
```

Good:
```csharp
foreach (var term in terms)
    query = query.Where(RecipesUtilities.MatchesTerm(term));

if (recipe is null) return NotFound();
```

---

## CS-05 Expression-bodied members (Warn)

A method or property whose body is a single `return` (or a single expression, including a `throw` expression) is written with `=>`, not a block. Applies to interface implementations too.

Bad (4 lines):
```csharp
public bool HasApiKey()
{
    return _apiKey != null;
}
```

Good (1 line):
```csharp
public bool HasApiKey() => _apiKey != null;
```

Why: same as CS-02, three lines saved every time.

---

## CS-06 Keep the original exception (Block)

When a `catch` throws a new exception, pass the caught one in as the inner exception. A bare `catch` that rethrows something new hides the real error (expired token, network failure, timeout) from logs and debugging. Custom exception classes take an optional `inner` parameter so they can carry it.

Bad:
```csharp
catch
{
    throw new ApiKeyNotValidException();
}
```

Good:
```csharp
catch (Exception ex)
{
    throw new ApiKeyNotValidException(inner: ex);
}
```

```csharp
public class ApiKeyNotValidException(
    string message = "The weather API key is not valid. Please check the key and try again.",
    Exception? inner = null) : Exception(message, inner)
{ }
```

---

## CS-07 async/await, not ContinueWith (Warn)

Use `async` and `await` rather than `.ContinueWith(...)` with `.Result`. If the task fails, `t.Result` throws an `AggregateException` wrapping the real error, so callers can no longer catch the exception they expect.

Bad:
```csharp
Task<IEnumerable<string>> ICredentialManager.GetAvailableRegionsAsync(CancellationToken ct) =>
    GetAvailableRegionsAsync(ct).ContinueWith(t => (IEnumerable<string>)t.Result, ct);
```

Good:
```csharp
async Task<IEnumerable<string>> ICredentialManager.GetAvailableRegionsAsync(CancellationToken ct) =>
    await GetAvailableRegionsAsync(ct);
```

---

## CS-08 Catch blocks log (Block)

A `catch` that does not rethrow should log the exception, using the logger available in that class. Quietly swallowing is sometimes the right call, but then it must be deliberate: add a `//` comment saying why. Flag any `catch` that neither rethrows, logs, nor explains itself.

Bad:
```csharp
catch
{
    return nutrients;
}
```

Good:
```csharp
catch (Exception ex)
{
    utils.logger.Log($"Could not load nutrition data: {ex.Message}", EventType.Error, nameof(GetNutritionData));
    return nutrients;
}
```

Also fine:
```csharp
catch (FormatException)
{
    // Unparseable quantities are expected from older imported recipes; treat them as missing
    return parsedQuantities;
}
```

---

## CS-09 Newer C# syntax, where the project supports it (Pref)

Before applying this rule, check the project's `.csproj` for `<TargetFramework>` and `<LangVersion>`. Older projects may not support these features, so only suggest each one where the language version allows it, and never as anything above a Pref.

- **File-scoped namespaces** (C# 10, .NET 6 and later): `namespace JBHAPICore.AppCode.Graphing;` instead of wrapping the file in `{ }`. Saves two lines and one indent level across the whole file.
- **Collection expressions** (C# 12, .NET 8 and later): `[]` and `[a, b]` instead of `new List<T>()` and `new List<T> { a, b }`. Shorter lines, which helps CS-02.

If the language version cannot be found, mention the suggestion once in the report rather than flagging every occurrence.

---

## CS-10 Regions (Pref)

Group the methods of AppCode / Utilities classes into `#region` blocks by function, so they collapse in Visual Studio, e.g. `#region Setup methods`, `#region Create functionality methods`, `#region Delete functionality methods`. Follow the order in FE-08 where the same kinds of method exist. Regions are optional in controllers and models. Flag regions that are opened but never closed.

```csharp
#region Cache methods

/// <summary>Returns the cached raw data.</summary>
/// <returns>The cached raw data, or null if nothing is cached.</returns>
public static List<RawData>? GetCachedRawData() => CachedRawData;

#endregion
```

---

## CS-11 String interpolation, not concatenation (Warn)

The C# twin of FE-09. When text and variables are combined, use an interpolated string rather than `+` or `string.Concat`. `string.Join` and `StringBuilder` in loops are fine.

Bad:
```csharp
var url = AppSettings.Api + "Risk/Get?clientId=" + clientId + "&projectId=" + projectId;
```

Good:
```csharp
var url = $"{AppSettings.Api}Risk/Get?clientId={clientId}&projectId={projectId}";
```

Long interpolated strings can still be split across lines with `+` to stay within CS-02, as in the `Problem(...)` detail in `examples/Controllers/RecipesController.cs`.

---

## CS-12 Explicit types, not var (Warn)

Declare variables with their actual type rather than `var`, so the type is clear without hovering over it or reading the right-hand side. This includes `foreach` loop variables. Where `new` would repeat the type, use target-typed `new()` to keep the line short.

`var` is the better choice, and is not flagged, for:

- anonymous types, which cannot be written any other way
- streams and readers (`var stream = await response.Content.ReadAsStreamAsync(ct);`)
- groupings from `GroupBy` (`IGrouping<,>` types are long and add nothing)
- results of async calls whose type is long or nested generics
- `out var` in `TryGetValue`, `TryRemove`, `TryParse` and similar
- sections and values read from configuration (`var section = config.GetSection("Scoring");`)

Bad:
```csharp
var total = await ordered.CountAsync(ct);
var recipe = new Recipe { ... };
foreach (var term in terms)
```

Good:
```csharp
int total = await ordered.CountAsync(ct);
Recipe recipe = new() { ... };
foreach (string term in terms)
```

---

# Model classes

No model-specific rules yet beyond CS-01 to CS-12. See `examples/MealPlanModels.cs` for a model file that passes.

# Controllers

See `examples/Controllers/RecipesController.cs` and its companion `examples/AppCode/RecipesUtilities.cs` for a controller that passes.

## CTRL-01 Route attribute (Block)

Every controller class has a `[Route("...")]` attribute.

```csharp
[Route("api/recipes")]
public class RecipesController(AppDbContext db) : ApiControllerBase
```

---

## CTRL-02 Endpoint attributes (Block)

Every action method has all of:

- an HTTP verb attribute: `[HttpGet]`, `[HttpPost]`, `[HttpPut]`, `[HttpPatch]` or `[HttpDelete]`
- `[EndpointSummary("...")]`
- `[EndpointDescription("...")]`
- a `[ProducesResponseType]` for every status code the method can return, including `401 Unauthorized`

To check the last point, match each return in the method body to a status code: `Ok` 200, `CreatedAtAction` / `Created` 201, `NoContent` 204, `BadRequest` or a `[FromBody]` model with validation attributes 400, `NotFound` 404, `Problem(statusCode: ...)` or `Conflict` its stated code. Flag codes returned but not declared, and codes declared but never returned.

Good:
```csharp
/// <summary>Gets a recipe with its steps in order.</summary>
/// <param name="id">Id of the recipe.</param>
/// <param name="ct">Cancels the request.</param>
[HttpGet("{id:guid}")]
[EndpointSummary("Get a recipe")]
[EndpointDescription("Returns a recipe with its steps in order.")]
[ProducesResponseType(typeof(RecipeDto), StatusCodes.Status200OK)]
[ProducesResponseType(StatusCodes.Status401Unauthorized)]
[ProducesResponseType(StatusCodes.Status404NotFound)]
public async Task<ActionResult<RecipeDto>> Get(Guid id, CancellationToken ct = default)
```

Why: the attributes drive the OpenAPI / Swagger docs, so the front-end team and clients see an accurate contract.

---

## CTRL-03 Public methods only (Warn)

Every method in a controller is a public action. Private or internal helper methods move to a companion class in `AppCode/` named after the controller, e.g. `RecipesController` gets `AppCode/RecipesUtilities.cs`, a `public static class` whose methods follow CS-03. The suffix is not fixed (`Utilities`, `Helper` and `Service` are all fine), as long as the class sits in `AppCode/` and is clearly paired with its controller. Private constants and the injected dependencies can stay in the controller.

Bad:
```csharp
public class RecipesController(AppDbContext db) : ApiControllerBase
{
    ...
    private static RecipeDto ToDto(Recipe r) => new(...);
}
```

Good:
```csharp
// AppCode/RecipesUtilities.cs
public static class RecipesUtilities
{
    /// <summary>Maps a recipe to its DTO, with its steps in order.</summary>
    /// <param name="r">The recipe, with its steps loaded.</param>
    public static RecipeDto ToDto(Recipe r) => new(...);
}
```

Why: controllers stay a thin, readable list of endpoints, and the helper logic can be unit tested directly.

---

## CTRL-04 Unit test for every action (Block)

Every controller action has a unit test, written to TEST-01 in `general.md`. When a commit adds or changes an action, look in the test project for `<ControllerName>Tests.cs` and a `[TestMethod]` with the same name as the action, and flag any action without one.

Tests use MSTest. Each edge case is a comment-labelled block inside the one test method:

```csharp
[TestMethod]
public void GetShoppingList()
{
    // Get shopping list
    var result1 = controller.GetShoppingList("week-1", "Vegetarian");
    Assert.IsInstanceOfType(result1, typeof(OkObjectResult));
    var resultContent1 = ((OkObjectResult)result1).Value as List<ShoppingListItemDto>;
    Assert.AreEqual(2, resultContent1.Count);

    // Unauthorised
    MockBuilder.SetControllerMockUserSession(controller, true);
    var result2 = controller.GetShoppingList("week-1", "Vegetarian");
    Assert.IsInstanceOfType(result2, typeof(UnauthorizedResult));

    // Invalid token
    MockBuilder.SetControllerMockUserSession(controller, validToken: false);
    var result3 = controller.GetShoppingList("week-1", "Vegetarian");
    Assert.IsInstanceOfType(result3, typeof(UnauthorizedResult));
}
```

Also check that the edge cases cover the status codes declared in CTRL-02: a 404 declared on the action but never tested is worth a Warn.

---

## CTRL-05 Thin controllers (Warn)

Controllers stay light. An action should only: check its input, run simple CRUD through EF (including filtering, ordering and paging a query), call into an AppCode / Utilities class for anything more, map the result to a DTO, and return. Flag actions with business logic in them: calculations, loops that build or transform data, multi-step rules, or a body running past roughly 20 lines. Move that logic into the controller's companion AppCode class (see CTRL-03) and call it from the action.

Bad: an action that loads a meal plan, loops over its recipes to work out nutrition per day, checks it against the plan's targets and builds a results object, all inline.

Good:
```csharp
MealPlan? plan = await db.MealPlans.Include(m => m.Recipes).FirstOrDefaultAsync(m => m.Id == id, ct);
if (plan is null) return NotFound();

NutritionResultsDto results = MealPlansUtilities.CalculateNutrition(plan);

return Ok(results);
```

Why: business logic in a controller can only be tested through HTTP, and gets copied when another endpoint needs it. In AppCode it can be unit tested directly and reused.

---

# AppCode / Utilities

See `examples/AppCode/WeatherApiKeyManager.cs` for a utilities class that passes.

## APP-01 Unit test for every public method (Block)

Every public method in an AppCode / Utilities class has a unit test, written to TEST-01 in `general.md`, the same as controller actions (CTRL-04). Look in the test project for `<ClassName>Tests.cs` and a `[TestMethod]` with the same name as the method, and flag any public method without one.

More AppCode / Utilities rules to follow.
