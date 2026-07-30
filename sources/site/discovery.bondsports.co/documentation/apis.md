# Source: https://discovery.bondsports.co/documentation/apis

Developer Documentation

# Bond Public APIs

A unified reference for organization developers building custom rental, program discovery, customer, cart, and checkout experiences on Bond's public APIs.

💡

Bond exposes two families of public APIs: **Rental APIs** for building custom booking flows (spaces, lessons, add-ons) and **Program APIs** for discovering programs, sessions, segments, events, and registration products. Authentication, customer, and cart endpoints are currently available for use with Rental APIs.

i

20+

Public endpoints

i

2

API families

i

1

Base URL

i

1

API key rule

---

## Base URLs

All APIs https://public.api.bondsports.co

Swagger UI https://public.api.bondsports.co/public-api/

OpenAPI JSON https://public.api.bondsports.co/public-api/bond-public-api.json

## Conventions

| Convention | Value |
| --- | --- |
| Versioning | v1 — all endpoints use `/v1/organization/{organizationId}/...` path prefix |
| Content type | `application/json` |
| Date format | `YYYY-MM-DD` or full timestamp `YYYY-MM-DDTHH:mm:ss.sssZ` |
| Time zone | UTC by default unless noted otherwise |
| Multi-select params | Comma-separated: `sports=tennis,pickleball` |
| Errors | Standard envelope: `{ statusCode, message, timestamp, path }` |
| Pagination | `page`, `offset`, `itemsPerPage` query params. Response includes `meta` with `totalItems`, `totalPages`, `currentPage`, `itemCount` |
| Expansions | Use `expand` query param to embed nested resources. Supports dot-notation: `expand=sessions.products.prices` |

## API LimitsDefault throughput and monthly quota per organization API key.

Public API usage is metered per organization. Limits apply to all requests authenticated with your org `X-Api-Key`, across rental, program, customer, and cart endpoints.

| Limit | Default | Description |
| --- | --- | --- |
| Rate | 50 requests per second | Sustained request rate allowed for your API key. |
| Burst | 100 requests | Short-term spike capacity above the sustained rate. |
| Quota | 1,000,000 requests per month | Total request volume included per calendar month. |

📬

Custom limits

Multi-facility organizations and high-traffic integrations often need higher throughput or quota. Bond works with partners on custom limits — reach out to [**Bond Customer Success**](mailto:customersuccess@bondsports.co) to discuss your expected volume and facility footprint.

Auth & Identity

🔑 Auth & Identity

Bond authentication has two layers: an org-level **API key** for all public REST calls, and the **Auth SDK** (`BondSportsApi`) for participant login, account creation, and authenticated user-specific calls.

⚠

**Bond recommends you keep the API key server-side.** Why? Performance and security

## Request Headers

| Header | Required on | How to use |
| --- | --- | --- |
| `X-Api-Key` / `x-api-key` | All public endpoints — portal, products, schedule, programs, sessions, events. | Org API key provided by Bond. Use responsibly. |
| `X-BondUserIdToken` | Participant-specific reads/writes. | Optional when `X-BondUserAccessToken` is present — the server can resolve the ID token from the access token. |
| `X-BondUserAccessToken` | Participant-specific reads/writes: current user, booking info, required products, create booking. | Provided by the [Auth SDK](https://discovery.bondsports.co/documentation/apis#auth-sdk) via `getApiConfig()` on generated client requests after the participant logs in or creates an account. |

## Auth SDKClient-side session management, participant login, and account creation.

🔑

The **Auth SDK** is a browser library centered on `BondSportsApi`. It wraps OAuth 2.0 Authorization Code + PKCE, stores tokens in browser storage, and exposes typed Public API clients generated from Bond's OpenAPI spec. `login()` redirects participants to your organization's Bond-hosted sign-in and account-creation page — a custom UI Bond sets up with you and that you can brand. Consuming apps should not wire auth headers manually; call `getApiConfig()` and pass that configuration to the generated client classes.

📬

Getting started

The [**Auth SDK**](https://discovery.bondsports.co/documentation/public%20URL%20for%20SDK%20download:%20https://sdk.bondsports.co/bond-sdk-latest.tgz) is provisioned per organization. To enable it for production, reach out to [**Bond Customer Success**](mailto:customersuccess@bondsports.co) — they will walk you through onboarding, your branded hosted auth UI, OAuth client settings, your public API key, and integration steps for your environment.

### Public API surface

| Capability | SDK method / pattern |
| --- | --- |
| Initialize | `new BondSportsApi(oauthConfig, apiKey, apiEndpoint?)` — Bond-provided OAuth settings (`authority`, `clientId`, etc.) for your partner hosted UI, your org public API key, optional Public API base URL (default `https://public.api.bondsports.co`) |
| Sign in / sign up | `login()` redirects to your branded hosted auth UI, where the participant can sign in or create an account. On the OAuth return URL, call `parseCallback()` when `code=` is present to exchange the code for tokens. |
| Sign out | `logout(organizationId)` calls the public auth logout endpoint when possible, clears stored tokens, and removes the OIDC user. |
| Session check | `getAuthStatus()` returns `true` when access + ID tokens are present and valid, or when a refresh token can renew an expired access token. |
| Public API calls | `getApiConfig()` returns OpenAPI `Configuration` with middleware that refreshes tokens when needed and injects `Content-Type`, `X-Api-Key`, and `X-BondUserAccessToken` on every request. Reuse one config for generated clients such as `ProgramsPublicApiApi`, `CartsPublicApiApi`, `OnlineBookingPublicApiApi`, and `UsersPublicApiApi`. |
| Profile completion | `updateProfileDetails()` patches required consumer fields after sign-up, then refreshes tokens. Required when the ID token claim `custom:consumerDataAdded` is not `true` — otherwise `getApiConfig()` throws. |
| User ID | `getUserId()` reads `custom:userId` from the stored ID token. |
| Token refresh | Automatic silent refresh ~60 seconds before access token expiry, plus on-demand refresh before API calls and inside `getApiConfig()` middleware. |
| Hosted checkout handoff | `tokenExchange(url)` exchanges the current session for a redirect to Bond-hosted pages (for example cart checkout on `bondsports.co`) using PKCE `#verifier=` on the return URL. |

ℹ

The SDK stores access and ID tokens in `sessionStorage` and the refresh token in `localStorage`. There are no session event hooks — poll `getAuthStatus()` or gate UI on the promise returned from `parseCallback()` / `login()`.

Customers & Family

👤 User & Family APIs

After login or account creation with the Auth SDK, use these endpoints to load the customer profile, resolve family members, and make the flow participant-aware. These calls apply to both rental and program booking flows.

GET Current user

`/v1/organization/{organizationId}/user`

Load the logged-in customer profile. Use `expand` to include family members, profile picture, address, or active memberships in a single call.

Path parameters

| Parameter | Type | Required | Description |
| --- | --- | --- | --- |
| organizationId | number | required | ID of the organization |

Query parameters

| Parameter | Type | Required | Description |
| --- | --- | --- | --- |
| expand | array<string> | optional | Embed nested objects. Options: `address`, `profile_picture`, `family`, `memberships` |

Headers

| Header | Required | Description |
| --- | --- | --- |
| X-Api-Key | required | Org API key |
| X-BondUserIdToken | required | From Auth SDK session |
| X-BondUserAccessToken | required | From Auth SDK session |

Response — ExtendedUserDto

| Field | Type | Description |
| --- | --- | --- |
| id | number | User ID |
| firstName | string | First name |
| lastName | string | Last name |
| email | string | Email address |
| phoneNumber | string | Phone number |
| birthDate | date-time | Date of birth |
| gender | GenderNameEnum | other | male | female | everyone |
| family | array<ExtendedUserDto> | Family members (present when `expand=family`) |
| customer | BasicCustomerDto | Customer record — includes `familyStatus`, `waiverSignedDate` |
| profilePicture | SimpleMediaDto | Present when `expand=profile_picture` |
| address | AddressDto | Present when `expand=address` |
| memberships | array<{id}> | Active membership IDs (present when `expand=memberships`) |

POST Create family members

`/v1/organization/{organizationId}/user/family/members`

Create one or more family members under the logged-in customer account. Returns the updated `ExtendedUserDto` array. After creation, rerun participant-specific eligibility and schedule calls with the new member's ID.

Path parameters

| Parameter | Type | Required | Description |
| --- | --- | --- | --- |
| organizationId | number | required | ID of the organization |

Query parameters

| Parameter | Type | Required | Description |
| --- | --- | --- | --- |
| expand | array<string> | optional | Embed on returned user. Options: `address`, `profile_picture`, `family`, `memberships` |

Request body — CreateFamilyMembersDto

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| members | array<CreateFamilyMemberDto> | required | Array of family members to create |
| familyId | number | optional | Optional family ID to assign the members to |

CreateFamilyMemberDto fields

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| firstName | string | required | First name |
| lastName | string | required | Last name |
| birthDate | date | optional | Date of birth — `YYYY-MM-DD` |
| gender | GenderNameEnum | optional | other | male | female | everyone |
| email | string (email) | optional | Email address |
| phoneNumber | string | optional | Phone number |
| address | AddressDto | optional | Address. Send `null` to omit |
| media | CreateSimpleMediaDto | optional | Profile picture |

Cart

🛒 Cart

Cart management spans two surfaces: **Cart APIs** for reading and mutating the server cart (get, remove item, close), and **Bond hosted checkout** on `bondsports.co` for payment and completion. The server cart is always the source of truth for pricing, taxes, and payable totals.

📋

**Cart lifecycle:** Create booking → refetch cart → remove/close as needed → send the participant to hosted checkout → Bond handles payment and completion. Always refetch after any mutation.

GET Get cart

`/v1/organization/{organizationId}/cart/{cartId}`

Return the full cart: line items, participants, add-ons, required products, discounts, taxes, approval state, and payable totals. This is the authoritative price source — always refetch after create, item removal, or before finalize.

Path parameters

| Parameter | Type | Required | Description |
| --- | --- | --- | --- |
| organizationId | number | required | ID of the organization |
| cartId | number | required | ID of the cart |

Response — PublicOrganizationCartDto (key fields)

| Field | Type | Description |
| --- | --- | --- |
| id | number | Cart ID |
| price | number | Total cart price |
| subtotal | number | Subtotal before tax |
| taxAmount | number | Total tax amount |
| discountAmount | number | Total discount amount |
| downpayment | number | Downpayment amount |
| minimumPrice | number | Minimum payable amount (purchasable items only) |
| minimumDownpayment | number | Minimum downpayment (purchasable items only) |
| status | CartStatusEnum | valid | invalid | unknown | processing |
| state | CartStateEnum | active | canceled | cleared | invoiced |
| cartItems | array<PublicCartItemDto> | Line items with per-item price, discounts, taxes, slots, children |
| taxes | array<CartTaxDto> | Cart-level tax breakdown |
| discounts | array<CartDiscountDto> | Cart-level discounts |
| prices | array<CartPricesDto> | Prices separated by purchase type (order vs purchase) |
| currency | CurrencyEnum | USD | CAD |

DELETE Remove cart item

`/v1/organization/{organizationId}/cart/{cartId}/cart-item/{cartItemId}`

Remove one line item from the cart. Returns the updated `PublicOrganizationCartDto`. Complex booking rows may have child items — always refetch before updating UI totals.

Path parameters

| Parameter | Type | Required | Description |
| --- | --- | --- | --- |
| organizationId | number | required | ID of the organization |
| cartId | number | required | ID of the cart |
| cartItemId | number | required | ID of the cart item to remove |

DELETE Close cart

`/v1/organization/{organizationId}/cart/{cartId}`

Close or clear an in-progress cart. Returns `GenericResponseDto { succeeded: boolean }`. Use when the customer abandons checkout or when input changes invalidate the current cart state.

Path parameters

| Parameter | Type | Required | Description |
| --- | --- | --- | --- |
| organizationId | number | required | ID of the organization |
| cartId | number | required | ID of the cart to close |

POST Finalize cart Future

`/v1/organization/{organizationId}/cart/{cartId}/finalize`

Planned REST surface for programmatic checkout finalization. **Not available for production use today.** For checkout and payment completion, send participants to [hosted cart checkout](https://discovery.bondsports.co/documentation/apis#cart-sdk) on `bondsports.co` instead of calling this endpoint.

⚠

When this endpoint ships, `amountToPay` must match the authoritative total from `GET /cart` — never derive it client-side. Until then, Bond handles finalization on the hosted checkout page.

Path parameters

| Parameter | Type | Required | Description |
| --- | --- | --- | --- |
| organizationId | number | required | ID of the organization |
| cartId | number | required | ID of the cart to finalize |

Request body — BasicPurchaseDto

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| amountToPay | number | optional | Amount to charge — must match `GET /cart` authoritative total |
| paymentMethodId | number | optional | Payment method ID if paying now |

## Hosted checkoutProduction payment and completion on bondsports.co.

✓

After you build a cart with the Public Cart APIs, send the participant to Bond's hosted checkout page, where customers will complete the checkout experience: add payment method, configure deposit amount and complete booking.

### Checkout URL

Redirect (or deep-link) the logged-in participant to:

Production https://bondsports.co/organization/{organizationId}/cart/{cartId}/checkout

| Path segment | Source |
| --- | --- |
| `{organizationId}` | Your Bond organization ID — the same value used in all Public API paths. |
| `{cartId}` | The cart ID returned from `POST /online-booking/create` or from `GET /cart/{cartId}` after you add items. |

### Integration flow

| Step | Who | What to do |
| --- | --- | --- |
| 1 — Build cart | Your backend | Use Public Cart APIs (create booking, get cart) with your org `X-Api-Key`. Treat `GET /cart` as the authoritative price source. |
| 2 — Authenticate | Participant browser | Log the participant in or create their account with the [Auth SDK](https://discovery.bondsports.co/documentation/apis#auth-sdk) so Bond can attach the session to checkout. If the participant is already authenticated on your site, use the Auth SDK `tokenExchange` flow when opening checkout so their session carries over to `bondsports.co`. |
| 3 — Open checkout | Participant browser | Navigate to the production checkout URL above (same tab or new tab). Bond renders order review, saved payment methods, and payment submission. |
| 4 — Complete | Bond hosted checkout | Bond finalizes the cart and issues the invoice/receipt. No custom finalize REST call is required from your integration. |

💡

**Minimum integration:** if the participant is already authenticated and you have a valid `cartId`, opening the checkout URL is sufficient. Pair hosted checkout with the Auth SDK whenever participants start on your own domain and need a seamless handoff to Bond.

⚠

The **Finalize cart REST endpoint** documented above remains a future Public API surface. For production checkout today, use hosted checkout — not a direct `POST /finalize` call from your app.

Rentals

🎿 Rental APIs

Build custom online booking flows for spaces, lessons, and rentals. The flow is sequential: Discover available slots → Personalize for the participant → Checkout via cart.

🏗

**Base URL:** `https://public.api.bondsports.co`

## The Rental FlowThree sequential phases — each unlocks the next.

Phase 1 — Discover

Browse, filter, and select a slot

Use the discovery APIs to render the public browsing path before the customer commits. Each portal is scoped by `organizationId`.

portal products schedule

Phase 2 — Personalize

Make the flow participant-aware

After Auth SDK login or sign-up, use the selected customer or family member to resolve eligibility, conflicts, required purchases, and forms.

userId family required products

Phase 3 — Checkout

Create, review, and finalize the cart

Create the booking only after participant, slots, add-ons, required purchases, and answers are known. The server cart is the source of truth.

create cart finalize

| Phase | Step | Path | What it answers |
| --- | --- | --- | --- |
| Discover | 1 — Portal | `/v1/organization/{orgId}/online-booking/portals/{portalId}` | What facilities, categories, and activities are available? |
| Discover | 2 — Products | `/v1/organization/{orgId}/category/{categoryId}/products` | Which products can be booked for this category? |
| Discover | 3 — Schedule settings | `/v1/organization/{orgId}/online-booking/schedule/settings` | What dates, durations, and resources are valid for this product? |
| Discover | 4 — Schedule slots | `/v1/organization/{orgId}/online-booking/schedule` | Which specific time slots are available per resource? |
| Personalize | 5 — User & family | `/v1/organization/{orgId}/user` · `/v1/organization/{orgId}/user/family/members` | Who is the participant? Are there family members? |
| Personalize | 6 — Booking info | `/v1/organization/{orgId}/online-booking/user/{userId}/booking-information` | What booking windows and limits apply to this participant? |
| Personalize | 7 — Required products | `/v1/organization/{orgId}/products/{productId}/user/{userId}/required` | Does the participant satisfy eligibility? What must they buy? |
| Personalize | 8 — Questionnaires | `/v1/organization/{orgId}/user/{userId}/checkout-questionnaires` · `/v1/organization/{orgId}/questionnaires/{questionnaireId}` | What forms or waivers still need to be completed? |
| Checkout | 9 — Create booking | `/v1/organization/{orgId}/online-booking/create` | Create reservation segments and attach to cart |
| Checkout | 10 — Get cart | `/v1/organization/{orgId}/cart/{cartId}` | What is the authoritative price, taxes, and total? |
| Checkout | 11 — Remove item (if needed) | `/v1/organization/{orgId}/cart/{cartId}/cart-item/{cartItemId}` | Remove a line item from the cart |
| Checkout | 12 — Close cart (if needed) | `/v1/organization/{orgId}/cart/{cartId}` | Abandon or clear the current cart |
| Checkout | 13 — Finalize (future) | `/v1/organization/{orgId}/cart/{cartId}/finalize` | Future REST finalize — use [hosted checkout](https://discovery.bondsports.co/documentation/apis#cart-sdk) in production today |

## Phase 1: DiscoverBuild the public browsing and slot-selection experience before checkout.

GETPortal bootstrap

`/v1/organization/{organizationId}/online-booking/portals/{portalId}`

Load portal configuration: facilities, categories, activities, defaults, views, branding, and opening-time context. Use at startup to avoid hardcoding category or facility options.

Path parameters

| Parameter | Type | Required | Description |
| --- | --- | --- | --- |
| organizationId | number | required | ID of the organization |
| portalId | number | required | ID of the portal |

Query parameters

| Parameter | Type | Required | Description |
| --- | --- | --- | --- |
| expand | array<string> | optional | Embed nested objects. Options: `media`, `opening_times`, `draft` |

Response — PublicOnlineBookingPortalDto (key fields)

| Field | Type | Description |
| --- | --- | --- |
| id | number | Portal ID |
| name | string | Portal name |
| options.defaultFacility | ExtendedFacilityDto | Default facility with timezone, media, openingTimes, linkSEO |
| options.facilities | array<ExtendedFacilityDto> | All available facilities |
| options.defaultCategory | ReservationProductCategoryDto | Default booking category |
| options.categories | array<ReservationProductCategoryDto> | All booking categories |
| options.defaultActivity | SportNameEnum | Default sport/activity |
| options.activities | array<SportNameEnum> | All available activities |
| options.defaultView | OnlineBookingViewsEnum | list | calendar | matrix |
| options.views | array<OnlineBookingViewsEnum> | Enabled views |
| options.enableStartTimeSelection | boolean | Whether time selection is enabled |
| options.startTimeIntervals | array<number> | Allowed start time intervals (minutes) |

GETProduct discovery

`/v1/organization/{organizationId}/category/{categoryId}/products`

List online-bookable products for a category with filters. Returns `ExtendedProductDto` objects including pricing schedules, activity times, questionnaire IDs, and package add-ons. Requery on filter change, login, or participant change.

Path parameters

| Parameter | Type | Required | Description |
| --- | --- | --- | --- |
| organizationId | number | required | ID of the organization |
| categoryId | number | required | ID of the category |

Query parameters

| Parameter | Type | Required | Description |
| --- | --- | --- | --- |
| page | integer | optional | 1-based page index (default 1) |
| offset | integer | optional | Zero-based offset — alternative to `page` |
| itemsPerPage | integer | optional | Results per page (default 30) |
| facilitiesIds | array<number> | optional | Filter by facility IDs |
| isAvailableOnline | boolean | optional | Filter to online-bookable products (auto-true for reservation categories) |
| sports | array<string> | optional | Filter by sport/activity |
| expand | array<string> | optional | Expand product data (see ProductExpandEnum) |
| userId | number | optional | Participant user ID — enables personalized results |
| search | string | optional | Fuzzy match on product name |

GETSchedule settings

`/v1/organization/{organizationId}/online-booking/schedule/settings`

Return booking controls for a product and facility: valid dates, available start times, allowed durations, and resource list. Returns `BookingScheduleSettingsDto` — use the `dates` array to populate a date picker and `resources` to show available spaces/instructors.

Path parameters

| Parameter | Type | Required | Description |
| --- | --- | --- | --- |
| organizationId | number | required | ID of the organization |

Query parameters

| Parameter | Type | Required | Description |
| --- | --- | --- | --- |
| facilityId | number | required | ID of the facility |
| productId | number | required | ID of the product |
| userId | number | optional | Participant ID — enables VIP advance window resolution |
| timeIncrements | array<number> | optional | Include available start times based on these increments (minutes) |
| duration | number | optional | Time slot duration in minutes (min 15) |
| date | string | optional | Date context — `YYYY-MM-DD` or `YYYY-MM-DDTHH:mm:ss` |
| expand | array<string> | optional | Expand resource info. Options: `metadata`, `media` |

GETSchedule slots

`/v1/organization/{organizationId}/online-booking/schedule`

Return resource-level time slots for the selected product, date, and duration. Returns `BookingScheduleDto` — iterate `resources[].timeSlots` to show available booking times per resource. Each slot includes `isAvailable`, `price`, and `timezone`.

Path parameters

| Parameter | Type | Required | Description |
| --- | --- | --- | --- |
| organizationId | number | required | ID of the organization |

Query parameters

| Parameter | Type | Required | Description |
| --- | --- | --- | --- |
| facilityId | number | required | ID of the facility |
| productId | number | required | ID of the product |
| date | string | required | Date — `YYYY-MM-DD` or `YYYY-MM-DDTHH:mm:ss` |
| userId | number | optional | Participant ID — member-aware availability + VIP advance window |
| timeIncrements | array<number> | optional | Available start time increments (minutes) |
| duration | number | optional | Slot duration in minutes (min 15) |
| resourcesIds | array<number> | optional | Filter by specific resource IDs |
| expand | array<string> | optional | Expand resource info. Options: `metadata`, `media` |

Response — ScheduleTimeSlotDto fields (per slot)

| Field | Type | Description |
| --- | --- | --- |
| startDate | YYYY-MM-DD | Slot start date |
| startTime | HH:mm:ss | Slot start time |
| endDate | YYYY-MM-DD | Slot end date |
| endTime | HH:mm:ss | Slot end time |
| price | number | Estimated price for this slot |
| timezone | string | Timezone of the slot |
| isAvailable | boolean | Whether this slot can be booked |
| spacesIds | array<number> | Available space IDs (instructor schedules only) |

## Phase 2: PersonalizeMake the flow participant-aware after login or account creation.

GETBooking information

`/v1/organization/{organizationId}/online-booking/user/{userId}/booking-information`

Fetch participant-specific booking context: past booked slots, active memberships, and booking settings (`advanceBookingWindow`, `minimumBookingNotice`, `maxBookingHours`). Use before confirming slot selection. Requery when participant, date range, category, or facility changes.

Path parameters

| Parameter | Type | Required | Description |
| --- | --- | --- | --- |
| organizationId | number | required | ID of the organization |
| userId | number | required | ID of the participant user |

Query parameters

| Parameter | Type | Required | Description |
| --- | --- | --- | --- |
| startDate | string | required | Start of date range — `YYYY-DD-MM` |
| endDate | string | required | End of date range — `YYYY-DD-MM` |
| categoryId | number | required | ID of the booking category |
| facilityId | number | required | ID of the facility |

Headers

| Header | Required | Description |
| --- | --- | --- |
| X-BondUserIdToken | required | From Auth SDK session |
| X-BondUserAccessToken | required | From Auth SDK session |

Response — UserBookingInformationDto

| Field | Type | Description |
| --- | --- | --- |
| slots | array<BasicTimeSlotDto> | User's past booked slots in the date range |
| members | array<BasicMembershipMemberDto> | User's active memberships (userId, membershipId, status) |
| settings.advanceBookingWindow | DurationDto | How far in advance booking is allowed — `{ amount, unit }` |
| settings.minimumBookingNotice | DurationDto | Minimum lead time before a slot can be booked |
| settings.maxBookingHours | DurationDto | Maximum booking duration |
| settings.maxSequentialBookings | DurationDto | Maximum sequential bookings allowed |

GETRequired products

`/v1/organization/{organizationId}/products/{productId}/user/{userId}/required`

Determine whether the participant satisfies required products (memberships, passes) and what purchase options remain. Returns an array of `ExtendedRequiredProductDto` — each has a `required: boolean` field indicating whether it must be purchased. Only send products the user is _actively purchasing_ in `requiredProducts[]`.

Path parameters

| Parameter | Type | Required | Description |
| --- | --- | --- | --- |
| organizationId | number | required | ID of the organization |
| productId | number | required | ID of the product being booked |
| userId | number | required | ID of the participant user |

Headers

| Header | Required | Description |
| --- | --- | --- |
| X-BondUserIdToken | required | From Auth SDK session |
| X-BondUserAccessToken | required | From Auth SDK session |

GETCheckout questionnaires

`/v1/organization/{organizationId}/user/{userId}/checkout-questionnaires`

Return only the questionnaires this user still needs to complete for checkout — excludes forms already answered in this cart or previously signed. Returns paginated `PublicCheckoutQuestionnaireDto` array with `isWaiver` flag.

Path parameters

| Parameter | Type | Required | Description |
| --- | --- | --- | --- |
| organizationId | number | required | ID of the organization |
| userId | number | required | ID of the participant user |

Query parameters

| Parameter | Type | Required | Description |
| --- | --- | --- | --- |
| questionnaireIds | array<number> | required | IDs of questionnaires to check for this checkout |
| page | integer | optional | Page number (default 1) |
| offset | integer | optional | Zero-based offset |
| itemsPerPage | integer | optional | Items per page (default 30) |
| cartId | number | optional | If provided, filters out questionnaires already answered in this cart |
| includeOrgWaiver | boolean | optional | Include org waiver if user hasn't signed it (default `true`) |
| expand | array<string> | optional | Embed nested objects. Options: `questions` |

GETQuestionnaire structure

`/v1/organization/{organizationId}/questionnaires/{questionnaireId}`

Load the public definition for a known questionnaire or waiver. Usually called with `expand=questions` to get full question structure, types, options, and mandatory flags.

Path parameters

| Parameter | Type | Required | Description |
| --- | --- | --- | --- |
| organizationId | number | required | ID of the organization |
| questionnaireId | number | required | ID of the questionnaire |

Query parameters

| Parameter | Type | Required | Description |
| --- | --- | --- | --- |
| expand | array<string> | optional | Embed nested objects. Options: `questions` |

Response — PublicQuestionnaireDto

| Field | Type | Description |
| --- | --- | --- |
| id | number | Questionnaire ID |
| title | string | Questionnaire title (e.g. "Health Waiver") |
| organizationId | number | Owning organization |
| questions | array<PublicQuestionDto> | Active questions (present when `expand=questions`) |
| questions\[\].id | number | Question ID |
| questions\[\].question | string | Question text |
| questions\[\].questionType | string | text | numeric | date | multipleChoices | singleChoice | yesNo | fileUpload | customWaiver |
| questions\[\].isMandatory | boolean | Whether answer is required |
| questions\[\].ordinal | number | Display order |
| questions\[\].metadata | QuestionMetaDataDto | For choice questions: `selectOptions[]`; for numeric: `numericFrom`, `numericTo` |

## Phase 3: Create BookingCreate reservation segments and attach them to a cart.

POSTCreate booking and cart

`/v1/organization/{organizationId}/online-booking/create`

Create reservation segments and attach them to a new or existing cart. Returns `PublicOrganizationCartDto` directly — immediately use this response as the cart, or refetch `GET /cart` for the latest state.

Path parameters

| Parameter | Type | Required | Description |
| --- | --- | --- | --- |
| organizationId | number | required | ID of the organization |

Headers

| Header | Required | Description |
| --- | --- | --- |
| X-BondUserIdToken | required | From Auth SDK session |
| X-BondUserAccessToken | required | From Auth SDK session |

Request body — CreateBookingDto

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| userId | number | required | Booking owner user ID |
| segments | array<CreateBookingSegmentDto> | required | One segment per selected slot |
| name | string | optional | Booking name |
| addons | array<CreateBookingAddonDto> | optional | Reservation-level add-ons: `{ productId, quantity }` |
| cartId | number | optional | Existing cart to append to. Omit to create new cart |
| answers | array<UserAnswersDto> | optional | Questionnaire answers: `{ userId, answers: [{ questionId, value }] }` |
| requiredProducts | array<AddCartItemDto> | optional | Products being actively purchased (not already-owned) |

CreateBookingSegmentDto fields

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| spaceId | number | required | Space/resource ID |
| activity | SportNameEnum | required | Sport/activity for this segment |
| facilityId | number | required | Facility ID |
| productId | number | required | Product ID being booked |
| slots | array<CreateBookingTimeSlotDto> | required | Time slots to book: `{ startDate, startTime, endDate, endTime }` all in `YYYY-MM-DD` / `HH:mm:ss` |
| instructorId | number | optional | Instructor ID for lesson/instructor bookings |
| name | string | optional | Segment name |
| addons | array<CreateBookingAddonDto> | optional | Segment-level add-ons: `{ productId, quantity }` |

## CreateBookingDto Rules

⚠

`CreateBookingDto` is the highest-risk request shape. If a custom integration gets this wrong, the cart may price incorrectly or fail validation.

📋

Segments

Send one segment per selected slot. Space bookings use `spaceId`. Instructor or lesson bookings use `instructorId` and may also include `spaceId`.

➕

Add-ons

Root `addons[]` are reservation-level. `segments[i].addons[]` are slot/hour-level. Send `productId` and `quantity` — not response-only cart labels.

🛒

Required products

`requiredProducts[]` should include only products actively selected for purchase. Already-owned memberships are eligibility context, not purchase lines.

✓

Cart truth

After create, `GET /cart/{cartId}` is authoritative for prices, taxes, discounts, memberships, add-ons, and payable totals.

## Booking Constraints & Validation

Before a slot reaches `CreateBookingDto`, Bond validates it against several org-configured constraints. Surfacing these constraints in your UI — rather than letting the server reject — produces the clearest experience for participants.

⏱ Minimum Booking Notice (`minimumBookingNotice`)

The minimum lead time (in minutes) required between now and a slot's start time. If a slot starts sooner than this window, it cannot be booked — Bond will reject the `CreateBookingDto` call.

- Value is returned in schedule settings or slot availability metadata.
- Filter slots client-side: `slot.startTime > now + minimumBookingNotice`.
- Show same-day slots as "unavailable" or hide them rather than letting users select and hit a server error.
- Common values: 60 min, 2 hours, 24 hours — varies per org and product.

📅 Advance Access Windows (`advanceAccessWindows`)

How far in advance a participant can book. Slots beyond the advance window appear in the schedule but cannot yet be booked — they are visible but gated on time.

- Standard advance window applies to all participants unless a VIP override is in effect (see below).
- Check the slot's `bookableFrom` or equivalent field against the current time before enabling selection.
- Display a "bookable from" date when a slot exists but is not yet open, so participants know when to return.
- Do not hide future slots entirely — visibility builds trust; just disable the "book" action until the window opens.

⭐ VIP Advance Access Windows

Certain membership tiers receive an extended advance booking window — they can book slots earlier than the standard window allows. This is configured per org and per product, and is resolved automatically when the participant's `userId` and JWT headers are passed in schedule and booking-info calls.

- VIP window is member-specific; it only applies after the participant is identified (logged-in flow).
- Call schedule with user JWT headers so the response reflects the participant's actual booking window.
- If a user's advance window differs from the public window, update the UI to reflect their earlier access date.
- Non-logged-in browsing shows the public/standard advance window only.

💳 Membership & Entitlement Discounts

Bond supports two categories of booking-time discounts that reduce the cart price automatically when eligibility is met.

- **Membership discounts** — applied when the participant holds an active membership that grants a rate reduction on the booked product. The membership is included as eligibility context (not as a purchase line) in `requiredProducts[]`. The cart response reflects the discounted total.
- **Question / questionnaire entitlement discounts** — applied when specific questionnaire answers qualify the participant for a reduced rate (e.g. age-based pricing, residency discounts). Answers are submitted via the questionnaire endpoint before `CreateBookingDto`; the resulting entitlement is resolved server-side.
- In both cases, **do not calculate discounts client-side** — always treat `GET /cart/{cartId}` as the authoritative price source after creating the booking.
- Show line items from the cart response (discounts, membership credits, taxes) verbatim in your checkout UI.

## Rental Flow Examples

Anonymous browse

- Get portal → products → schedule settings → schedule.
- Use API key from a trusted server or BFF.
- Prompt for login or account creation before participant-specific gates, forms, create booking, or checkout.

Member-aware booking

- Authenticate with the Auth SDK (sign in or create an account).
- Get user/family, then requery products and schedule with selected `userId` where supported.
- Call booking-information and required-products before checkout.

Space booking with add-ons

- Discover slots, then build one segment per selected space slot.
- Put reservation add-ons in root `addons[]` and slot/hour add-ons in segment `addons[]`.
- Create booking/cart, refetch cart, then finalize or submit request.

Instructor or lesson booking

- Use schedule calls to discover eligible instructors, spaces, dates, durations, and times.
- Build segments with `instructorId` and include `spaceId` when the lesson also requires a space.
- Run required-products and forms for the selected participant, then create/refetch/finalize.

Membership-gated rental

- Call required-products for selected product and participant.
- Skip purchase when already satisfied; show valid purchase options when not satisfied.
- Send only actively selected purchases in `requiredProducts[]` and let the cart response determine membership lines and totals.

Programs

📋 Program APIs

Public, read-only endpoints for discovering organizations' programs, sessions, segments, events, and registration products. Use these to build program listing pages, registration flows, and event calendars.

🏗

**Base URL:** `https://public.api.bondsports.co`  ·  **All paths prefixed with** `/api/organization/{organizationId}/...`

## Enumerations

Program types

classcliniccamplessonclub\_teamleaguetournament

Sports

softballbasketballfootballsoccerbowlingtennisvolleyballpickleballhockeylacrossegolfswimmingyogafitnesscyclingrunningbasketballbaseballdancemartial\_artsgymnasticsfigure\_skatingice\_skatingskiingsnowboardingrugbycrickethandballfutsalsquashracquetballbadmintoncrossfitboxingkickboxingrowingsailingsurfingtriathloncheerother\+ more

Gender & Levels

**Gender:** male female

**Levels:** beginner intermediate advanced semipro

## List ProgramsReturns programs for an organization with filters, embedded sessions, and products via expand.

GET /organization/{organizationId}/programs

**Query Parameters**

| Name | Type | Default | Description |
| --- | --- | --- | --- |
| page | integer | 1 | 1-based page index. |
| offset | integer | — | Zero-based offset (alternative to page). |
| itemsPerPage | integer | 30 | Number of items per page. |
| programTypes | array\[string\] | — | Filter by program type(s). See Program types. |
| sports | array\[string\] | — | Filter by sport(s). See Sports list. |
| gender | string | — | Filter by allowed gender. |
| levels | array\[string\] | — | Filter by level(s) of play. |
| search | string | — | Fuzzy match on program or session name. |
| includePast | boolean | false | Include programs whose sessions are entirely in the past. |
| startDate | date | — | Programs with sessions starting on/after this date. |
| endDate | date | — | Programs with sessions ending on/before this date. |
| expand | array\[string\] | — | Embed nested resources. See expand options below. |

Expand options

- `accountingCodes` — Embed accounting codes linked to the returned programs.
- `sessions` — Embed all sessions belonging to the program.
- `sessions.requiredProducts` — Required products a registrant must hold, at the session level.
- `sessions.accountingCodes` — Accounting codes for each session.
- `sessions.products` — All sellable products tied to each session.
- `sessions.products.prices` — Detailed price tiers for each session product.
- `sessions.products.requiredProducts` — Product-level dependencies a buyer must have.
- `sessions.products.entitlementDiscounts` — Membership-based discounts on product price.
- `sessions.products.accountingCodes` — Accounting codes for each product.

**Response shape**

```
{ "meta": { /* pagination */ }, "data": [ Program, ... ] }
```

## List Sessions for a ProgramReturns sessions belonging to a program. Behavior mirrors sessions embedded via expand.

GET /organization/{organizationId}/programs/{programId}/sessions

**Query Parameters**

| Name | Type | Default | Description |
| --- | --- | --- | --- |
| page / offset / itemsPerPage | integer | 1 / — / 30 | Pagination controls. |
| gender | string | — | Filter by allowed gender. |
| levels | array\[string\] | — | Filter by level(s). |
| search | string | — | Fuzzy match on session name. |
| searchByProgram | boolean | false | Also search by program name. |
| includePast | boolean | false | Include past sessions. |
| startDate / endDate | date | — | Date range filter. |
| expand | array\[string\] | — | See expand options below. |

Expand options

- `accountingCodes` — Accounting codes for each session.
- `requiredProducts` — Items a registrant must have/buy at the session level.
- `products` — All sellable products tied to each session.
- `products.prices` — Detailed price tiers for each session product.
- `products.requiredProducts` — Membership requirements before purchase.
- `products.entitlementDiscounts` — Membership-based discounts.
- `products.accountingCodes` — Accounting codes per product.

ℹ

Key session fields: `isSegmented` — if `true`, use the Segments endpoint to drill into weeks/divisions. `facility.timezone` — all times are in the facility's TZ. Registration windows: `registrationStartDate`, `earlyRegistrationStartDate`, `lateRegistrationStartDate`, plus corresponding end dates.

## List Products for a SessionReturns sellable products tied to a session: registrations, passes, add-ons.

GET /organization/{organizationId}/programs/{programId}/sessions/{sessionId}/products

**Query Parameters**

| Name | Type | Default | Description |
| --- | --- | --- | --- |
| page / offset / itemsPerPage | integer | 1 / — / 30 | Pagination controls. |
| expand | array\[string\] | — | `prices`, `requiredProducts`, `entitlementDiscounts`, `accountingCodes` |

**Key product fields**

| Field | Type | Description |
| --- | --- | --- |
| id / name | integer / string | Product ID and display name. |
| quantity | integer | Number of events/segments included. |
| isAll | boolean | If `true`, applies to all events in session; if `false`, limited by quantity. |
| isPunchPass | boolean | `true` if product is a punch pass. |
| isProRated | boolean | Whether the price is prorated over remaining events. |
| startDate / endDate | date | Product validity/purchase window. |
| prices | array\[Price\] | Price tiers with id, name, price (cents), currency, start/end dates. Present when expanded. |
| downpayment | number | Optional downpayment amount. |

## List Segments for a SessionReturns segments (e.g., weeks, slot groups) for segmented sessions.

GET /organization/{organizationId}/programs/{programId}/sessions/{sessionId}/segments

**Query Parameters**

| Name | Type | Description |
| --- | --- | --- |
| page / offset / itemsPerPage | integer | Pagination controls. |
| startDate / endDate | date | Filter segments by date range. |
| expand | array\[string\] | `activityTimes` (recurring schedule), `capacity` (spots left) |

ℹ

Use `availabilityStatus` (`available`, `full`, `waitlist`) and `registrationWindowStatus` for enrollment state. When `expand=capacity`, response includes `participantsNumber` and `spotsLeft`. Use `expand=activityTimes` to get recurring schedule (e.g., _Mondays 10:00–11:00_).

## List Events for a SessionReturns all events for a non-segmented session. For segmented sessions, use the segment events endpoint.

GET /organization/{organizationId}/programs/{programId}/sessions/{sessionId}/events

**Query Parameters**

| Name | Type | Description |
| --- | --- | --- |
| page / offset / itemsPerPage | integer | Pagination controls. |
| startDate / endDate | date | Filter events by date range. |
| expand | array\[string\] | `resources` (courts, fields, rooms), `capacity` (spots left) |

⚠

If the session has `isSegmented: true`, this endpoint will **not** return events. Use **List events for a segment** instead.

## List Events for a SegmentReturns events for a specific segment within a segmented session.

GET /organization/{organizationId}/programs/{programId}/sessions/{sessionId}/segments/{segmentId}/events

**Query Parameters**

| Name | Type | Description |
| --- | --- | --- |
| page / offset / itemsPerPage | integer | Pagination controls. |
| startDate / endDate | date | Filter events by date range. |
| expand | array\[string\] | `resources`, `capacity` |

**Event fields**

Each event includes: `id`, `title`, `startDate`/`endDate`, `timezone`, `registrationWindowStatus` (open, closed, late, waitlist, not\_opened\_yet), `maxParticipants`, `isWaitlistEnabled`. With `expand=capacity`: `participantsNumber`, `spotsLeft`. With `expand=resources`: resources array with id and name.

## Program API Examples

Search programs — pickleball clinics this fall with sessions

```
GET /api/organization/42/programs
  ?programTypes=clinic
  &sports=pickleball
  &startDate=2025-09-01
  &endDate=2025-12-31
  &expand=sessions
  &itemsPerPage=50
```

Get sessions for a program with product pricing

```
GET /api/organization/42/programs/987/sessions
  ?expand=products,products.prices
```

Get all events for a session with resources and capacity

```
GET /api/organization/42/programs/987/sessions/654/events
  ?expand=resources,capacity
```

Get segment events for Week 1 only

```
GET /api/organization/42/programs/987/sessions/654/segments/655/events
```

Paginate programs — page 2

```
GET /api/organization/42/programs?page=2&itemsPerPage=30
```

Reference

## Error Responses

All errors use a consistent envelope:

```
{
  "statusCode": 401,
  "message": "UNAUTHORIZED",
  "timestamp": "2025-09-09T11:37:18.025Z",
  "path": "/api/organization/123/programs"
}
```

| Field | Type | Description |
| --- | --- | --- |
| statusCode | integer | HTTP status code. |
| message | string | Human-readable error summary. |
| timestamp | string | Time the error was generated (ISO 8601). |
| path | string | The request path that generated the error. |

Bond Sports Developer Documentation — Public APIs

[Swagger UI](https://public.api.bondsports.co/public-api/) [OpenAPI JSON](https://public.api.bondsports.co/public-api/bond-public-api.json)