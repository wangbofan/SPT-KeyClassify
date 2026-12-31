using System.Reflection;
using SPTarkov.Common.Models.Logging;
using SPTarkov.Server.Core.Helpers.Profile;
using SPTarkov.Server.Core.Services.Ragfair;

namespace KeyClassify;

/// <summary>
///     SPT copies the handbook into in-memory lookups the first time anything asks for a handbook price or
///     category, and keeps those copies for the lifetime of the server:
///     <list type="bullet">
///         <item><description><see cref="HandbookHelper" /> clones the handbook into <c>_handbookPriceCache</c> (prices + item -> category).</description></item>
///         <item><description><see cref="RagfairLevelService" /> (new in SPT 5.0) caches the category tree and item -> category map in <c>_categories</c> / <c>_itemCategories</c> for the per-category flea level lock.</description></item>
///     </list>
///     If another mod (or the server itself while loading profiles) touched either one before this mod re-grouped
///     the keys, the flea market would keep filtering by the old category ids and the new map categories would show
///     up empty (or be level locked by the old categories). Dropping the caches makes the next caller rebuild them
///     from the handbook we just changed.
/// </summary>
internal static class HandbookCacheRefresher
{
    private const string HandbookCacheFieldName = "_handbookPriceCache";

    private static readonly string[] RagfairLevelCacheFieldNames = ["_categories", "_itemCategories"];

    private const string LogPrefix = "[KeyClassify]";

    public static void Refresh(HandbookHelper handbookHelper, RagfairLevelService ragfairLevelService, ISptLogger<KeyClassifyPlugin> logger)
    {
        ResetHandbookCache(handbookHelper, logger);
        ResetRagfairLevelCache(ragfairLevelService, logger);
    }

    private static void ResetHandbookCache(HandbookHelper handbookHelper, ISptLogger<KeyClassifyPlugin> logger)
    {
        try
        {
            var field = typeof(HandbookHelper).GetField(HandbookCacheFieldName, BindingFlags.Instance | BindingFlags.NonPublic);
            if (field is null)
            {
                logger.Warning($"{LogPrefix} SPT changed how it caches the handbook ('{HandbookCacheFieldName}' was not found). The handbook itself is fine, but the flea market filter may still use the categories from before this mod ran.");
                return;
            }

            var wasBuilt = field.GetValue(handbookHelper) is not null;
            field.SetValue(handbookHelper, null);

            if (wasBuilt)
            {
                logger.Info($"{LogPrefix} Dropped SPT's cached handbook lookup so the flea market rebuilds it with the map categories.");
            }
        }
        catch (Exception exception)
        {
            logger.Warning($"{LogPrefix} Could not reset SPT's cached handbook lookup ({exception.Message}). The handbook itself is fine, but the flea market filter may still use the categories from before this mod ran.");
        }
    }

    private static void ResetRagfairLevelCache(RagfairLevelService ragfairLevelService, ISptLogger<KeyClassifyPlugin> logger)
    {
        try
        {
            var wasBuilt = false;
            var resetAny = false;

            foreach (var fieldName in RagfairLevelCacheFieldNames)
            {
                var field = typeof(RagfairLevelService).GetField(fieldName, BindingFlags.Instance | BindingFlags.NonPublic);
                if (field is null)
                {
                    logger.Warning($"{LogPrefix} SPT changed how its flea level service caches the handbook ('{fieldName}' was not found). The handbook itself is fine, but the per-category flea level lock may still use the categories from before this mod ran.");
                    continue;
                }

                wasBuilt |= field.GetValue(ragfairLevelService) is not null;
                field.SetValue(ragfairLevelService, null);
                resetAny = true;
            }

            if (resetAny && wasBuilt)
            {
                logger.Info($"{LogPrefix} Dropped SPT's cached flea level lookup so it rebuilds it with the map categories.");
            }
        }
        catch (Exception exception)
        {
            logger.Warning($"{LogPrefix} Could not reset SPT's cached flea level lookup ({exception.Message}). The handbook itself is fine, but the per-category flea level lock may still use the categories from before this mod ran.");
        }
    }
}
