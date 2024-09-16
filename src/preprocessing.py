class Preprocesing():
    def clean_data(self,data):
        clean_data = data.pivot_table(
            index = ['timestamp_measured', 'station_number'], 
            columns = 'formula', 
            values = 'value').reset_index()
        
        return clean_data
    
    def normalize(salf, data):
        pass