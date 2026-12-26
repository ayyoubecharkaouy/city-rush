extends Camera3D

const MIN_HEIGHT := 65.0
const MAX_HEIGHT := 9000.0
const ZOOM_FACTOR := 1.2

var touches: Dictionary[int, Vector2] = {}


func _process(delta: float) -> void:
	var direction := Input.get_vector("ui_left", "ui_right", "ui_up", "ui_down")
	position += Vector3(direction.x, 0, direction.y) * size * delta


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseButton:
		if event.pressed and event.button_index == MOUSE_BUTTON_WHEEL_UP:
			_zoom(ZOOM_FACTOR, event.position)
		elif event.pressed and event.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			_zoom(1.0 / ZOOM_FACTOR, event.position)
	elif event is InputEventMouseMotion and event.button_mask & MOUSE_BUTTON_MASK_LEFT:
		_pan(event.relative)
	elif event is InputEventScreenTouch:
		if event.pressed:
			touches[event.index] = event.position
		else:
			touches.erase(event.index)
	elif event is InputEventScreenDrag and touches.has(event.index):
		var previous := touches[event.index]
		touches[event.index] = event.position
		if touches.size() == 1:
			_pan(event.position - previous)
		elif touches.size() == 2:
			var other: Vector2 = touches[1 - touches.keys().find(event.index)]
			var distance := previous.distance_to(other)
			if distance > 0.0:
				_zoom(event.position.distance_to(other) / distance, (event.position + other) * 0.5)


func _pan(pixels: Vector2) -> void:
	var metres_per_pixel := size / get_viewport().get_visible_rect().size.y
	position -= Vector3(pixels.x, 0, pixels.y) * metres_per_pixel


func _zoom(factor: float, anchor: Vector2) -> void:
	var before := project_ray_origin(anchor)
	size = clampf(size / maxf(factor, 0.01), MIN_HEIGHT, MAX_HEIGHT)
	position += before - project_ray_origin(anchor)
