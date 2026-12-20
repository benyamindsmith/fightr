#' Official UFC Division and Pound-for-Pound Rankings
#'
#' A dataset containing the official UFC athlete rankings across all weight
#' classes and pound-for-pound lists, scraped weekly from UFC.com.
#'
#' @format A data frame with 5 variables:
#' \describe{
#'   \item{division}{Character. Weight class or pound-for-pound division name
#'     (e.g., \code{"Men's Pound-for-Pound Top Rank"}, \code{"Lightweight"}).}
#'   \item{rank}{Integer. Athlete's current rank within the division. \code{0}
#'     denotes the reigning division champion (or top-featured P4P banner
#'     athlete), and \code{1} through \code{15} denote ranked contenders.}
#'   \item{fighter_name}{Character. Full name of the ranked fighter.}
#'   \item{rank_change}{Character. Weekly movement indicator relative to the
#'     previous ranking update (e.g., \code{"Rank increased by 1"}, \code{"NR"},
#'     or empty string \code{""} if unchanged).}
#'   \item{profile_url}{Character. Direct URL to the fighter's official UFC.com
#'     profile page.}
#' }
#'
#' @source \url{https://www.ufc.com/rankings}
#' @name ufc_rankings
#' @docType data
#' @keywords datasets
NULL
