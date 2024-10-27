import pandas as pd
import os
import panel as pn
from widgets import pollutant_selector

who_limits = {'NO2': 25, 'O3': 100} 

@pn.depends(pollutant_selector.param.value)
def markdown(pollutant):
    path = os.path.join(os.getcwd(),'data', f'predictions_{pollutant}.csv')
    predictions = pd.read_csv(path)

    level = predictions[pollutant].iloc[-3]
    who_limit = who_limits[pollutant]
    ratio = "{:.2f}".format(level/who_limit)
    if pollutant == 'NO2':
        text = pn.pane.Markdown(
            f"<h2>Additional information about {pollutant}</h2>"
            f"<div style='font-size: 14pt;'> NO2 is one of six major pollutants in the world. \n \
            It is produced during the combustion of fossil fuels at high temperatures, such as coal, oil, natural gas, or diesel. \n \
            High levels of NO2 are associated with respiratory diseases and premature deaths.</div>"
            f"<div style='font-size: 14pt;'> <strong>The NO2 level in Utrecht today is currently {ratio} times the air quality guidelines set by the World Health Organization (WHO)</strong></div>"
            "<div style='font-size: 14pt;'> The gauges on the right display the predicted level of pollution for the current day. The color inside the graph varies based on how the levels of pollution compare to the world health organization guidelines. The colors are associated to the risk of exposure."
            "<div style='font-size: 14pt;'> - 🟩 : low </div>"
            "<div style='font-size: 14pt;'> - 🟨 : moderate </div>"
            "<div style='font-size: 14pt;'>- 🟧 : considerable </div>"
            "<div style='font-size: 14pt;'>- 🟥 : danger </div>" ,
            sizing_mode="stretch_width"
        )
    else:
        text = pn.pane.Markdown( 
            f"<h2> Additional information about {pollutant}</h2>"
            f"<div style='font-size: 14pt;'>Ozone (O3) is a highly reactive gas consisting of three oxygen atoms and is commonly referred to as “smog”. \n \
            Ozone naturally occurs in the stratosphere through the interaction of sunlight with oxygen (O2), forming the ozone layer that protects against harmful ultraviolet radiation. \n \
            However, ozone also forms at ground levels in the troposphere through reactions involving volatile organic compounds (VOCs), NOx, and sunlight. VOCs originate from sources such as chemical plants, gasoline stations, oil-based paints, auto repair shops, and printing facilities. \n  </div>"
            f"<div style='font-size: 14pt;'><strong>The O3 level in Utrecht is currently {ratio} times the air quality guidelines set by the World Health Organization (WHO)</strong></div>"
            "<div style='font-size: 14pt;'>The gauges on the right display the predicted level of pollution for the current day. The color inside the graph varies based on how the levels of pollution compare to the world health organization guidelines. The colors are associated to the risk of exposure."
            "<div style='font-size: 14pt;'> - 🟩 : low </div>"
            "<div style='font-size: 14pt;'> - 🟨 : moderate </div>"
            "<div style='font-size: 14pt;'>- 🟧 : considerable </div>"
            "<div style='font-size: 14pt;'>- 🟥 : danger </div>" ,

            sizing_mode="stretch_width")
    

        
    return text