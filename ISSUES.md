# BlogBase Workshop Issues

1. **Title:** Search accepts unsafe SQL input  
   **Label:** security  
   **Description:** Searching by title can be abused by specially crafted input so the query behaves in unintended ways.  
   **Difficulty/Points:** hard (3 points)

2. **Title:** Login accepts any password for known users  
   **Label:** security  
   **Description:** If a username exists, the login flow allows access even when the entered password is wrong.  
   **Difficulty/Points:** hard (3 points)

3. **Title:** Homepage slows down as post count grows  
   **Label:** performance  
   **Description:** Loading the homepage performs extra database work for each post, which becomes inefficient with more content.  
   **Difficulty/Points:** medium (2 points)

4. **Title:** Post body can render unsafe HTML  
   **Label:** security  
   **Description:** Content displayed on a post page is rendered in a way that can execute untrusted HTML/JS from stored data.  
   **Difficulty/Points:** hard (3 points)

5. **Title:** Homepage has no result limit  
   **Label:** performance  
   **Description:** The posts list always loads everything at once, which can hurt performance when the dataset is large.  
   **Difficulty/Points:** medium (2 points)

6. **Title:** Missing post page crashes instead of handling gracefully  
   **Label:** bug  
   **Description:** Opening a post URL with an invalid ID causes an application error instead of showing a friendly not-found page.  
   **Difficulty/Points:** medium (2 points)

7. **Title:** Like button does not persist likes  
   **Label:** bug  
   **Description:** Users can click like, but the updated value is lost and does not remain after reloading the page.  
   **Difficulty/Points:** medium (2 points)

8. **Title:** Search input text is hard to read  
   **Label:** ui-ux  
   **Description:** The search field styling has poor contrast, making typed text difficult to see.  
   **Difficulty/Points:** medium (2 points)

9. **Title:** No mobile-responsive styling  
   **Label:** ui-ux  
   **Description:** The layout is not adapted for small screens and lacks responsive behavior for phones/tablets.  
   **Difficulty/Points:** medium (2 points)

10. **Title:** Browser tab title never changes by page  
    **Label:** good first issue  
    **Description:** Every page uses the same fixed tab title, so users cannot easily distinguish views in browser tabs.  
    **Difficulty/Points:** good first issue (1 point)

11. **Title:** Login link style not applied  
    **Label:** good first issue  
    **Description:** The login navigation item does not receive its intended CSS styling due to a small naming mismatch.  
    **Difficulty/Points:** good first issue (1 point)

12. **Title:** Footer year is outdated and hardcoded  
    **Label:** good first issue  
    **Description:** The footer always shows an old fixed year instead of staying current automatically.  
    **Difficulty/Points:** good first issue (1 point)
