import pygame
import random
import math

# Initialize Pygame
pygame.init()

# Constants
SCREEN_WIDTH = 1024
SCREEN_HEIGHT = 768
FPS = 60

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (34, 139, 34)
BLUE = (135, 206, 235)
BROWN = (139, 69, 19)
YELLOW = (255, 215, 0)
RED = (255, 0, 0)
GRAY = (128, 128, 128)
LIGHT_BLUE = (173, 216, 230)
DARK_GREEN = (0, 100, 0)

class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.size = 20
        self.speed = 5
        self.color = RED
        self.resources = {
            'wood': 0,
            'stone': 0,
            'food': 0
        }
    
    def move(self, dx, dy):
        # Normalize diagonal movement
        if dx != 0 and dy != 0:
            dx *= 0.707  # 1/sqrt(2)
            dy *= 0.707
        
        self.x += dx * self.speed
        self.y += dy * self.speed
        
        # Keep player on screen
        self.x = max(self.size, min(SCREEN_WIDTH - self.size, self.x))
        self.y = max(self.size, min(SCREEN_HEIGHT - self.size, self.y))
    
    def draw(self, screen):
        # Draw player as a circle
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.size)
        # Draw direction indicator
        pygame.draw.circle(screen, WHITE, (int(self.x), int(self.y)), 3)
    
    def get_rect(self):
        return pygame.Rect(self.x - self.size, self.y - self.size, 
                          self.size * 2, self.size * 2)

class Resource:
    def __init__(self, x, y, resource_type):
        self.x = x
        self.y = y
        self.type = resource_type
        self.size = 15
        self.collected = False
        
        # Set color based on type
        if resource_type == 'wood':
            self.color = BROWN
        elif resource_type == 'stone':
            self.color = GRAY
        elif resource_type == 'food':
            self.color = YELLOW
    
    def draw(self, screen):
        if not self.collected:
            # Draw resource as a diamond shape
            points = [
                (self.x, self.y - self.size),
                (self.x + self.size, self.y),
                (self.x, self.y + self.size),
                (self.x - self.size, self.y)
            ]
            pygame.draw.polygon(screen, self.color, points)
            pygame.draw.polygon(screen, BLACK, points, 2)
    
    def get_rect(self):
        return pygame.Rect(self.x - self.size, self.y - self.size,
                          self.size * 2, self.size * 2)
    
    def collect(self, player):
        if not self.collected:
            distance = math.sqrt((self.x - player.x)**2 + (self.y - player.y)**2)
            if distance < self.size + player.size:
                player.resources[self.type] += 1
                self.collected = True
                return True
        return False

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("8-Direction Movement Game")
        self.clock = pygame.time.Clock()
        self.running = True
        
        # Create player
        self.player = Player(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        
        # Create resources
        self.resources = []
        
        # Camera offset for world scrolling
        self.camera_x = 0
        self.camera_y = 0
        
        # World size (larger than screen)
        self.world_width = SCREEN_WIDTH * 2
        self.world_height = SCREEN_HEIGHT * 2
        
        # Spawn resources after world dimensions are set
        self.spawn_resources()
        
    def spawn_resources(self):
        # Spawn wood resources
        for _ in range(15):
            x = random.randint(50, self.world_width - 50)
            y = random.randint(50, self.world_height - 50)
            self.resources.append(Resource(x, y, 'wood'))
        
        # Spawn stone resources
        for _ in range(10):
            x = random.randint(50, self.world_width - 50)
            y = random.randint(50, self.world_height - 50)
            self.resources.append(Resource(x, y, 'stone'))
        
        # Spawn food resources
        for _ in range(20):
            x = random.randint(50, self.world_width - 50)
            y = random.randint(50, self.world_height - 50)
            self.resources.append(Resource(x, y, 'food'))
    
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
    
    def update(self):
        # Handle input for 8-directional movement
        keys = pygame.key.get_pressed()
        dx = dy = 0
        
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx = -1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx = 1
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            dy = -1
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            dy = 1
        
        # Move player
        if dx != 0 or dy != 0:
            self.player.move(dx, dy)
        
        # Update camera to follow player
        self.camera_x = self.player.x - SCREEN_WIDTH // 2
        self.camera_y = self.player.y - SCREEN_HEIGHT // 2
        
        # Keep camera within world bounds
        self.camera_x = max(0, min(self.world_width - SCREEN_WIDTH, self.camera_x))
        self.camera_y = max(0, min(self.world_height - SCREEN_HEIGHT, self.camera_y))
        
        # Check resource collection
        for resource in self.resources:
            resource.collect(self.player)
    
    def draw_background(self):
        # Draw sky
        self.screen.fill(LIGHT_BLUE)
        
        # Draw ground (grass)
        ground_y = SCREEN_HEIGHT // 2
        pygame.draw.rect(self.screen, GREEN, (0, ground_y, SCREEN_WIDTH, SCREEN_HEIGHT - ground_y))
        
        # Draw some clouds
        for i in range(5):
            cloud_x = (i * 200 + 100) % SCREEN_WIDTH
            cloud_y = 50 + (i * 30) % 100
            pygame.draw.ellipse(self.screen, WHITE, (cloud_x, cloud_y, 60, 30))
            pygame.draw.ellipse(self.screen, WHITE, (cloud_x + 20, cloud_y - 10, 50, 30))
            pygame.draw.ellipse(self.screen, WHITE, (cloud_x + 40, cloud_y, 60, 30))
    
    def draw_world(self):
        # Draw world boundaries
        pygame.draw.rect(self.screen, BLACK, (0, 0, self.world_width, self.world_height), 3)
        
        # Draw some trees on the ground
        ground_y = SCREEN_HEIGHT // 2
        for i in range(20):
            tree_x = (i * 150 + 100) % self.world_width
            tree_y = ground_y + 50 + (i * 100) % (self.world_height - ground_y - 100)
            if tree_y > ground_y:
                # Tree trunk
                pygame.draw.rect(self.screen, BROWN,
                               (tree_x - 5, tree_y, 10, 40))
                # Tree leaves
                pygame.draw.circle(self.screen, DARK_GREEN,
                                 (tree_x, tree_y - 10), 25)
    
    def draw_resources(self):
        for resource in self.resources:
            if not resource.collected:
                # Adjust resource position based on camera
                draw_x = resource.x - self.camera_x
                draw_y = resource.y - self.camera_y
                
                # Only draw if resource is on screen
                if -50 < draw_x < SCREEN_WIDTH + 50 and -50 < draw_y < SCREEN_HEIGHT + 50:
                    temp_x, temp_y = resource.x, resource.y
                    resource.x, resource.y = draw_x, draw_y
                    resource.draw(self.screen)
                    resource.x, resource.y = temp_x, temp_y
    
    def draw_player(self):
        # Adjust player position based on camera
        draw_x = self.player.x - self.camera_x
        draw_y = self.player.y - self.camera_y
        
        temp_x, temp_y = self.player.x, self.player.y
        self.player.x, self.player.y = draw_x, draw_y
        self.player.draw(self.screen)
        self.player.x, self.player.y = temp_x, temp_y
    
    def draw_ui(self):
        # Draw resource counter
        font = pygame.font.Font(None, 36)
        y_offset = 10
        
        for resource_type, count in self.player.resources.items():
            text = font.render(f"{resource_type.capitalize()}: {count}", True, BLACK)
            self.screen.blit(text, (10, y_offset))
            y_offset += 40
        
        # Draw instructions
        font_small = pygame.font.Font(None, 24)
        instructions = [
            "Use WASD or Arrow Keys to move",
            "Collect resources!",
            "ESC to quit"
        ]
        
        y_offset = SCREEN_HEIGHT - 80
        for instruction in instructions:
            text = font_small.render(instruction, True, BLACK)
            self.screen.blit(text, (10, y_offset))
            y_offset += 25
    
    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            
            # Draw everything
            self.draw_background()
            self.draw_world()
            self.draw_resources()
            self.draw_player()
            self.draw_ui()
            
            pygame.display.flip()
            self.clock.tick(FPS)
        
        pygame.quit()

# Run the game
if __name__ == "__main__":
    game = Game()
    game.run()