import folium

m = folium.Map(location=[2.940594,9.910191], zoom_start=16)
markerA = folium.Marker(location=[2.940594,9.910191],
                        tooltip='Fashion',
                        icon=folium.Icon(color='blue'),
                        draggable=False).add_to(m)
markerB = folium.Marker(location=[2.940594,9.910191],
                        icon=folium.DivIcon(
                            icon_size=(150,36),
                            icon_anchor=(22,60),
                            html="<div style='font-size: 12px; color: lightblue, font-weight:bold;'>Fashion</div>"
                            ),
                        draggable=False).add_to(m)
map_html = m.get_root().render()
map_html = map_html.replace('<body>', '<body>')
with open("map.html", "w", encoding="utf-8") as f:
    f.write(map_html)