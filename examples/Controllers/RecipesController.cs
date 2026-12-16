// External Components
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;

// Internal Components
using MealPlanner.Api.AppCode;
using MealPlanner.Api.Data;
using MealPlanner.Api.Entities;
using MealPlanner.Api.Models;

namespace MealPlanner.Api.Controllers;

[Route("api/recipes")]
public class RecipesController(AppDbContext db) : ApiControllerBase
{
    private const int MaxSearchTerms = 10;

    /// <summary>Lists the cuisines a recipe can have, for the Cuisine dropdown.</summary>
    [HttpGet("cuisines")]
    [EndpointSummary("List cuisines")]
    [EndpointDescription("Returns the cuisines a recipe can have, for the Cuisine dropdown.")]
    [ProducesResponseType(typeof(string[]), StatusCodes.Status200OK)]
    [ProducesResponseType(StatusCodes.Status401Unauthorized)]
    public ActionResult<string[]> ListCuisines() => Ok(Enum.GetNames<Cuisine>());

    /// <summary>Lists recipes ordered by name, one page at a time, filtered by optional search terms.</summary>
    /// <param name="page">1-based page number.</param>
    /// <param name="pageSize">Items per page, capped at 100.</param>
    /// <param name="search">Search terms, separated by spaces or commas. Empty for no filter.</param>
    /// <param name="ct">Cancels the request.</param>
    [HttpGet]
    [EndpointSummary("List recipes")]
    [EndpointDescription("Returns recipes ordered by name, one page at a time, each with how many meal plans use it. "
        + "`search` is split into terms on spaces and commas; every term must appear in the recipe's name or "
        + "description (case-insensitive).")]
    [ProducesResponseType(typeof(PagedResult<RecipeSummaryDto>), StatusCodes.Status200OK)]
    [ProducesResponseType(StatusCodes.Status401Unauthorized)]
    public async Task<ActionResult<PagedResult<RecipeSummaryDto>>> List(int page = 1, int pageSize = 25,
        string search = "", CancellationToken ct = default)
    {
        IQueryable<Recipe> query = db.Recipes.AsNoTracking();
        IEnumerable<string> terms = search
            .Split([' ', ',', ';'], StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries)
            .Distinct(StringComparer.OrdinalIgnoreCase).Take(MaxSearchTerms);

        page = Math.Max(1, page);
        pageSize = Math.Clamp(pageSize, 1, MaxPageSize);
        foreach (string term in terms)
            query = query.Where(RecipesUtilities.MatchesTerm(term));

        IOrderedQueryable<Recipe> ordered = query.OrderBy(r => r.Name).ThenBy(r => r.Id);
        int total = await ordered.CountAsync(ct);
        List<RecipeSummaryDto> items = await ordered.Skip((page - 1) * pageSize).Take(pageSize)
            .Select(r => new RecipeSummaryDto(r.Id, r.Name, r.Cuisine, r.Steps.Count, r.Steps.Sum(s => s.Minutes),
                r.Description, db.MealPlans.Count(m => m.RecipeIds.Contains(r.Id))))
            .ToListAsync(ct);

        return Ok(new PagedResult<RecipeSummaryDto>(total, page, pageSize, items));
    }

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
    {
        Recipe? recipe = await db.Recipes.AsNoTracking().Include(r => r.Steps).FirstOrDefaultAsync(r => r.Id == id, ct);

        return recipe is null ? NotFound() : Ok(RecipesUtilities.ToDto(recipe));
    }

    /// <summary>Creates a recipe. Step order is taken from the position in the list.</summary>
    /// <param name="request">The recipe's details and steps.</param>
    /// <param name="ct">Cancels the request.</param>
    [HttpPost]
    [EndpointSummary("Create a recipe")]
    [EndpointDescription("Creates a recipe. Step order is taken from the position in the list.")]
    [ProducesResponseType(typeof(RecipeDto), StatusCodes.Status201Created)]
    [ProducesResponseType(StatusCodes.Status400BadRequest)]
    [ProducesResponseType(StatusCodes.Status401Unauthorized)]
    public async Task<ActionResult<RecipeDto>> Create([FromBody] SaveRecipeRequest request,
        CancellationToken ct = default)
    {
        DateTime now = DateTime.UtcNow;
        Recipe recipe = new()
        {
            Id = Guid.NewGuid(),
            CreatedAt = now,
            CreatedBy = CurrentUser,
        };

        RecipesUtilities.Apply(recipe, request, now);

        db.Recipes.Add(recipe);
        await db.SaveChangesAsync(ct);

        return CreatedAtAction(nameof(Get), new { id = recipe.Id }, RecipesUtilities.ToDto(recipe));
    }

    /// <summary>Replaces a recipe's details and its whole list of steps.</summary>
    /// <param name="id">Id of the recipe.</param>
    /// <param name="request">The recipe's new details and steps.</param>
    /// <param name="ct">Cancels the request.</param>
    [HttpPut("{id:guid}")]
    [EndpointSummary("Update a recipe")]
    [EndpointDescription("Replaces a recipe's details and its whole list of steps.")]
    [ProducesResponseType(typeof(RecipeDto), StatusCodes.Status200OK)]
    [ProducesResponseType(StatusCodes.Status400BadRequest)]
    [ProducesResponseType(StatusCodes.Status401Unauthorized)]
    [ProducesResponseType(StatusCodes.Status404NotFound)]
    public async Task<ActionResult<RecipeDto>> Update(Guid id, [FromBody] SaveRecipeRequest request,
        CancellationToken ct = default)
    {
        Recipe? recipe = await db.Recipes.Include(r => r.Steps).FirstOrDefaultAsync(r => r.Id == id, ct);
        if (recipe is null) return NotFound();

        recipe.Steps.Clear();
        RecipesUtilities.Apply(recipe, request, DateTime.UtcNow);
        await db.SaveChangesAsync(ct);

        return Ok(RecipesUtilities.ToDto(recipe));
    }

    /// <summary>Deletes a recipe and its steps. Refused with 409 while any meal plan still uses it.</summary>
    /// <param name="id">Id of the recipe.</param>
    /// <param name="ct">Cancels the request.</param>
    [HttpDelete("{id:guid}")]
    [EndpointSummary("Delete a recipe")]
    [EndpointDescription("Deletes a recipe and its steps. Refused with 409 while any meal plan still uses it.")]
    [ProducesResponseType(StatusCodes.Status204NoContent)]
    [ProducesResponseType(StatusCodes.Status401Unauthorized)]
    [ProducesResponseType(StatusCodes.Status404NotFound)]
    [ProducesResponseType(StatusCodes.Status409Conflict)]
    public async Task<IActionResult> Delete(Guid id, CancellationToken ct = default)
    {
        Recipe? recipe = await db.Recipes.FirstOrDefaultAsync(r => r.Id == id, ct);
        if (recipe is null) return NotFound();

        int inUse = await db.MealPlans.CountAsync(m => m.RecipeIds.Contains(id), ct);
        if (inUse > 0)
            return Problem(statusCode: StatusCodes.Status409Conflict, title: "Recipe is in use",
                detail: $"{inUse} meal {(inUse == 1 ? "plan uses" : "plans use")} this recipe. "
                + "Remove it from them or delete them first.");

        db.Recipes.Remove(recipe);
        await db.SaveChangesAsync(ct);

        return NoContent();
    }
}
