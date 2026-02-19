import pyglet

win = pyglet.window.Window()
size = 36
circle = pyglet.shapes.Circle(win.width//2, win.height//2, size, color=(255, 255, 255))


@win.event
def on_draw():
    win.clear()
    circle.draw()


@win.event
def on_key_press(symbol, modifiers):
    global size, circle

    if symbol == pyglet.window.key.UP:
        size += 10
        print(f'UP. size: {size}')
    elif symbol == pyglet.window.key.DOWN:
        size -= 10
        print(f'DOWN. size: {size}')
    elif symbol == pyglet.window.key.ESCAPE:
        pyglet.app.exit()

    circle.radius = size


pyglet.app.run()
