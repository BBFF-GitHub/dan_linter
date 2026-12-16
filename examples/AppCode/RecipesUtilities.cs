// External Components
using Microsoft.EntityFrameworkCore;
using System.Linq.Expressions;

// Internal Components
using MealPlanner.Api.Entities;
using MealPlanner.Api.Models;

namespace MealPlanner.Api.AppCode;

/// <summary>Helpers for RecipesController: search matching, applying save requests and mapping to DTOs.</summary>
public static class RecipesUtilities
{
    /// <summary>Builds a filter for recipes whose name or description contains the term, case-insensitive.</summary>
    /// <param name="term">A single search term. LIKE wildcards in it are escaped, so they match literally.</param>
    public static Expression<Func<Recipe, bool>> MatchesTerm(string term)
    {
        // Escape character passed explicitly: without it "_" can't be found.
        string pattern = $"%{term.Replace("\\", "\\\\").Replace("%", "\\%").Replace("_", "\\_")}%";

        return r => EF.Functions.ILike(r.Name, pattern, "\\")
            || (r.Description != null && EF.Functions.ILike(r.Description, pattern, "\\"));
    }

    /// <summary>Copies a save request onto a recipe, adding its steps in list order.</summary>
    /// <param name="recipe">The recipe to update. Its existing steps must already be cleared.</param>
    /// <param name="request">The details and steps to apply.</param>
    /// <param name="now">Timestamp recorded as the recipe's last update.</param>
    public static void Apply(Recipe recipe, SaveRecipeRequest request, DateTime now)
    {
        int order = 1;

        recipe.Name = request.Name.Trim();
        recipe.Description = string.IsNullOrWhiteSpace(request.Description) ? null : request.Description.Trim();
        recipe.Cuisine = request.Cuisine;
        recipe.UpdatedAt = now;

        foreach (SaveRecipeStepRequest step in request.Steps)
        {
            // Id left unset on purpose: EF generates it and treats the row as new. A pre-set key on a child added to an
            // already-tracked parent (the Update path) is taken as an existing row, so EF would send an UPDATE that
            // matches nothing.
            recipe.Steps.Add(new RecipeStep
            {
                Order = order++,
                Instruction = step.Instruction.Trim(),
                Minutes = step.Minutes,
                IsHandsOn = step.IsHandsOn,
            });
        }
    }

    /// <summary>Maps a recipe to its DTO, with its steps in order.</summary>
    /// <param name="r">The recipe, with its steps loaded.</param>
    public static RecipeDto ToDto(Recipe r) => new(r.Id, r.Name, r.Description, r.Cuisine,
        r.Steps.OrderBy(s => s.Order).Select(s => new RecipeStepDto(s.Order, s.Instruction, s.Minutes, s.IsHandsOn))
            .ToList(), r.CreatedAt, r.CreatedBy);
}
