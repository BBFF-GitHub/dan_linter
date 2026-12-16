// External Components
using System.ComponentModel.DataAnnotations;

// Internal Components
using MealPlanner.Api.Entities;

namespace MealPlanner.Api.Models;

/// <summary>A shopping list exported for a meal plan.</summary>
public record MealPlanShoppingListDto(string DownloadUrl, ShoppingListFormat Format);

/// <summary>A nutrition target the plan is checked against, in table order.</summary>
public record NutritionTargetDto(Nutrient Nutrient, TargetDirection Direction, double AmberLimit, double RedLimit,
    IReadOnlyList<MealType> MealTypes, IReadOnlyList<Guid> PersonIds);

/// <summary>The targets a new plan for a household starts with: those of the latest plan for the same household
/// that has any. Empty, with no source, when there is none.</summary>
public record TargetDefaultsDto(Guid? SourcePlanId, string? SourcePlanName, IReadOnlyList<NutritionTargetDto> Targets);

/// <summary>A meal plan as shown in the list.</summary>
public record MealPlanListItemDto(Guid Id, string Name, Guid HouseholdId, string HouseholdName, DateOnly StartDate,
    DateOnly? EndDate, MealPlanStatus Status, int ProgressPercent, string[] Tags, int TargetCount);

/// <summary>A full meal plan.</summary>
public record MealPlanDto(Guid Id, string Name, string[] Tags, DateOnly StartDate, DateOnly? EndDate,
    Guid HouseholdId, Guid? DietProfileId, IReadOnlyList<Guid> RecipeIds, string? Notes, MealPlanStatus Status,
    int ProgressPercent, IReadOnlyList<MealPlanShoppingListDto> ShoppingLists, IReadOnlyList<NutritionTargetDto> Targets,
    DateTime CreatedAt, string? CreatedBy);

/// <summary>Request body for creating or replacing a meal plan.</summary>
public record SaveMealPlanRequest
{
    [Required, StringLength(200)]
    public string Name { get; init; } = string.Empty;

    [MaxLength(20)]
    public List<string> Tags { get; init; } = [];

    /// <summary>The first day the plan covers. Required.</summary>
    public DateOnly StartDate { get; init; }

    public Guid HouseholdId { get; init; }

    public Guid? DietProfileId { get; init; }

    [MaxLength(50)]
    public List<Guid> RecipeIds { get; init; } = [];

    [StringLength(2000)]
    public string? Notes { get; init; }

    [MaxLength(10)]
    public List<SaveShoppingListRequest> ShoppingLists { get; init; } = [];

    /// <summary>The targets in table order. Replaces the plan's whole list.</summary>
    [MaxLength(50)]
    public List<SaveNutritionTargetRequest> Targets { get; init; } = [];
}

/// <summary>A nutrition target in a create or update meal plan request.</summary>
public record SaveNutritionTargetRequest
{
    public Nutrient Nutrient { get; init; }

    public TargetDirection Direction { get; init; }

    /// <summary>Daily amount past which the nutrient is flagged amber.</summary>
    [Range(0, 100_000)]
    public double AmberLimit { get; init; }

    /// <summary>Daily amount past which the nutrient is flagged red: at or above amber for Maximum, at or below it
    /// for Minimum.</summary>
    [Range(0, 100_000)]
    public double RedLimit { get; init; }

    /// <summary>The meals the target applies to. At least one.</summary>
    [MaxLength(5)]
    public List<MealType> MealTypes { get; init; } = [];

    /// <summary>People in the household to limit the target to. Empty for everyone.</summary>
    [MaxLength(20)]
    public List<Guid> PersonIds { get; init; } = [];
}

/// <summary>A shopping list in a create or update meal plan request.</summary>
public record SaveShoppingListRequest
{
    [Required, StringLength(2048)]
    public string DownloadUrl { get; init; } = string.Empty;

    public ShoppingListFormat Format { get; init; }
}

/// <summary>Request body for updating a meal plan's status, e.g. from the planning service.</summary>
public record UpdateMealPlanStatusRequest
{
    public MealPlanStatus Status { get; init; }

    /// <summary>0-100. Ignored for Completed (always 100).</summary>
    [Range(0, 100)]
    public int? ProgressPercent { get; init; }

    /// <summary>Optional text for the activity log entry this change writes.</summary>
    [StringLength(2000)]
    public string? Message { get; init; }
}

/// <summary>An entry in a meal plan's activity log.</summary>
public record MealPlanEventDto(DateTime Timestamp, EventLevel Level, string Message);
