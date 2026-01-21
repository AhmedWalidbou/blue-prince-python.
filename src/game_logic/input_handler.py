import pygame

class InputHandler:
    def __init__(self, game):
        self.game = game
        self.save_key_pressed = False
        self.load_key_pressed = False

    def handle_input(self):
        """
        Handles all user input in a single, consolidated event loop.
        Fixes event-loss bugs and keybinding conflicts.
        """
        # Process all events in a single loop
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False

            # --- Handle Key Up ---
            # Used to reset one-shot key presses (like save/load)
            if event.type == pygame.KEYUP:
                if event.key == pygame.K_F5:
                    self.save_key_pressed = False
                elif event.key == pygame.K_F9:
                    self.load_key_pressed = False

            # --- Handle Key Down ---
            if event.type == pygame.KEYDOWN:
                # Always allow Escape to quit the game
                if event.key == pygame.K_ESCAPE:
                    # In 'playing' state, it just cancels menus.
                    # In other states, it might exit the state or the game.
                    if self.game.game_state == "playing":
                        pass  # Or add a pause menu
                    elif self.game.game_state == "food_selection":
                        self.game.game_state = "playing"
                    else:
                        return False  # Exit game from other states

                # --- Game State: Welcome ---
                if self.game.game_state == "welcome":
                    self.game.start_game()

                # --- Game State: Playing ---
                elif self.game.game_state == "playing":
                    # 1. Check for specific actions (Dig, Eat, etc.)
                    # Check for Dig (Shift+D) *before* Move Right (D)
                    if event.key == pygame.K_d and (event.mod & pygame.KMOD_SHIFT):
                        # --- MODIFIED: Removed direct UI call ---
                        self.game.dig_spot()
                        # --- END MODIFIED ---
                    
                    elif event.key == pygame.K_e:  # 'E' key to eat food
                        self.game.start_food_selection()
                    
                    elif event.key == pygame.K_c:  # 'C' key to open chest
                        # --- MODIFIED: Removed direct UI call ---
                        self.game.open_chest()
                        # --- END MODIFIED ---
                    
                    elif event.key == pygame.K_l:  # 'L' key to open locker
                        # --- MODIFIED: Removed direct UI call ---
                        self.game.open_locker()
                        # --- END MODIFIED ---
                    
                    # 2. Check for direction selection (sets pending_move)
                    elif event.key == pygame.K_UP or event.key == pygame.K_z:
                        self.game.pending_move = (-1, 0)
                    elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                        self.game.pending_move = (1, 0)
                    elif event.key == pygame.K_LEFT or event.key == pygame.K_q:
                        self.game.pending_move = (0, -1)
                    elif event.key == pygame.K_RIGHT or event.key == pygame.K_d:
                        # This is safe because Shift+D was checked first
                        self.game.pending_move = (0, 1)

                    # 3. Check for action confirmation (SPACE)
                    elif event.key == pygame.K_SPACE:
                        if self.game.pending_move:
                            d_row, d_col = self.game.pending_move
                            # move_player will handle logic (open door or move to room)
                            self.game.move_player(d_row, d_col)
                            self.game.pending_move = None  # Clear after successful move
                        else:
                            # --- MODIFIED: Removed direct UI call ---
                            # The game logic itself will now queue this message
                            self.game._add_ui_event("show_message", text="Select a direction first.")
                            # --- END MODIFIED ---

                    # 4. Check for Save/Load
                    elif event.key == pygame.K_F5:  # F5 to save game
                        if not self.save_key_pressed:
                            success = self.game.save_game()
                            message = "Game saved successfully!" if success else "Failed to save game!"
                            # --- MODIFIED: Removed direct UI call ---
                            self.game._add_ui_event("show_message", text=message)
                            # --- END MODIFIED ---
                            self.save_key_pressed = True
                    
                    elif event.key == pygame.K_F9:  # F9 to load game
                        if not self.load_key_pressed:
                            success = self.game.load_game()
                            message = "Game loaded successfully!" if success else "Failed to load game!"
                            # --- MODIFIED: Removed direct UI call ---
                            self.game._add_ui_event("show_message", text=message)
                            # --- END MODIFIED ---
                            self.load_key_pressed = True

                # --- Game State: Room Selection ---
                elif self.game.game_state == "room_selection":
                    if event.key == pygame.K_LEFT:
                        self.game.select_previous_room()
                    elif event.key == pygame.K_RIGHT:
                        self.game.select_next_room()
                    elif event.key == pygame.K_RETURN:
                        self.game.confirm_room_selection()
                    elif event.key == pygame.K_d:
                        self.game.reroll_room_choices()

                # --- Game State: Food Selection ---
                elif self.game.game_state == "food_selection":
                    if event.key == pygame.K_LEFT:
                        self.game.select_previous_food()
                    elif event.key == pygame.K_RIGHT:
                        self.game.select_next_food()
                    elif event.key == pygame.K_RETURN:
                        self.game.confirm_food_selection()
                    # Escape key is handled globally at the top

                # --- Game State: Shop ---
                elif self.game.game_state == "shop":
                    if event.key == pygame.K_ESCAPE:
                        self.game.exit_shop()
                    elif event.key == pygame.K_LEFT:
                        self.game.select_previous_shop_item()
                    elif event.key == pygame.K_RIGHT:
                        self.game.select_next_shop_item()
                    elif event.key == pygame.K_RETURN:
                        # --- MODIFIED: Removed direct UI call ---
                        # purchase_shop_item now adds its own event
                        self.game.purchase_shop_item()
                        # --- END MODIFIED ---
                
                # --- Game State: Game Over / Win ---
                elif self.game.game_state in ["game_over", "win"]:
                    return False  # Exit the game

        return True