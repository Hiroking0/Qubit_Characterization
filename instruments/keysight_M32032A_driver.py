import sys
import numpy as np
import keysightSD1 as ks
import matplotlib.pyplot as plt
import time

# --- AWG Settings ---
DAC_RATE = 1e9  # 1 GSa/s for M3202A
CHANNEL_I = 1  # Use channel 1 for the I (in-phase) signal
CHANNEL_Q = 2    # Use channel 2 for the Q (out-of-phase) signal
AWG_AMPLITUDE = 1.0  # Set AWG output amplitude [V]

# --- Pulse Parameters (defining our π/2 pulse) ---
PI_HALF_AMP = 0.8         # Normalized amplitude of the pulse (-1.0 to 1.0)
PI_HALF_DURATION_S = 30e-9  # 40 ns total pulse duration
PI_HALF_SIGMA_S = PI_HALF_DURATION_S / 6  # Standard deviation for the Gaussian shape

# --- Ramsey Experiment Sweep Parameters ---
START_IDLE_S = 0          # Start sweep at 0 idle time
END_IDLE_S = 1e-6         # Sweep up to 15 µs idle time
NUM_STEPS = 4_000         # Number of points in the sweep

# --- Waveform IDs for AWG memory ---
PI_HALF_PULSE_ID = 1
IDLE_PULSE_ID = 2

# ---- AWG Connection Parameters ---
AWG_PRODUCT = "M3202A" # Product's model number
CHASSIS = 1                           # Chassis number holding product
AWG_SLOT = 3         # Slot number of product in chassis
START_DELAY = 0
CYCLES = 1
PRESCALAR = 10

# Establish path to keysightSD1 package
sys.path.append(r'C:\Program Files (x86)\Keysight\SD1\Libraries\Python')

class Waveform_Records:
    def __init__(self):
        self._dict = {}
        self.temp_ID = 0
    
    def add(self, waveform_csv, ID, label):
        if isinstance(ID, int):
            ID = str(ID)
        if ID not in self._dict.keys():
            self._dict[ID] = {'label':label, 'values':waveform_csv}
        else: 
            print('ID already exists.')

    def change_label(self, ID, new_label):
        if ID in self._dict.keys():
            self._dict[ID]['label'] = new_label
        else:
            print('Waveform does not exist.')

    #getter
    def get(self, ID):
        if isinstance(ID, int):
            ID = str(ID)
        return self._dict[ID]

    def get_values(self, ID):
        if isinstance(ID, int):
            ID = str(ID)
        return self._dict[ID]['values']
    
    def get_label(self, ID):
        if isinstance(ID, int):
            ID = str(ID)
        return self._dict[ID]['label']
    
    def get_ID(self, label):
        for key in  self._dict.keys:
            if self.get(key)['label'] == label:
                return key
            else:
                print('Waveform does not exist.')


    #visualization
    def visualize(self, ID):
        if isinstance(ID, int):
            ID = str(ID)
        waveform = self.get(ID)
        plt.plot(waveform['values'], label = waveform['label'] )
    
    def tabulate(self):
        print("ID : DESCRIB")
        for ea_key in self._dict.keys:
            print(ea_key, ' :' , self._dict[ea_key]['label'])
    
    @staticmethod
    def generate_ID():
        return np.random.randint(0,9999)

    
WAVEFORM_RECORDS = Waveform_Records()
            
class KsAwg(ks.SD_AOU):
    def __init__(self):
        super().__init__()

    def open_channel(self, channel, amplitude):
        self.channelWaveShape(channel, ks.SD_Waveshapes.AOU_AWG)
        self.channelAmplitude(channel, amplitude)
            
    def load(self, waveform_csv, ID = Waveform_Records.generate_ID(), label = 'add label'):
        wave_obj = ks.SD_Wave()
        wave_obj.newFromArrayDouble(ks.SD_WaveformTypes.WAVE_ANALOG, waveform_csv)
        self.waveformLoad(wave_obj, ID)
        WAVEFORM_RECORDS.add(waveform_csv, ID, label)

    def queue_waveform(self, channel, ID_or_label, start_delay = START_DELAY, cycles = CYCLES, prescalar = PRESCALAR ):
        ID_or_lavel = str(ID_or_lavel)
        try:
            if ID_or_label in  WAVEFORM_RECORDS._dict.keys:
                ID = int(ID_or_lavel)
                self.AWGqueueWaveform(channel, ID, ks.SD_TriggerModes.SWHVITRIG, start_delay, cycles, prescalar)

        except:
            for key in  WAVEFORM_RECORDS._dict.keys:
                if WAVEFORM_RECORDS.get(key)['label'] == ID_or_label:
                    ID = int(key)
                    self.AWGqueueWaveform(channel, ID, ks.SD_TriggerModes.SWHVITRIG, start_delay, cycles, prescalar)
    
    



    # def stop_and_close():
